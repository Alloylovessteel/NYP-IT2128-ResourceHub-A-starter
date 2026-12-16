"""Supplied baseline: retained functionality and selected protections."""
from pathlib import Path
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session
from resourcehub.crypto import initialise_keys, load_session_secret, load_document_cipher
from resourcehub.db import make_engine, write_transaction
from resourcehub.models import User, Resource, Document, DocumentGrant
from resourcehub.policies import new_allocation_allowed
from resourcehub.seed import initialise_database
from .conftest import NOW, login, post

def test_persistent_keys(tmp_path):
    initialise_keys(tmp_path)
    a = (tmp_path / 'document.key').read_bytes()
    s = load_session_secret(tmp_path)
    initialise_keys(tmp_path)
    assert (tmp_path / 'document.key').read_bytes() == a, 'Expected behaviour not met: persistent keys.'
    assert load_session_secret(tmp_path) == s, 'Expected behaviour not met: persistent keys.'

def test_allocation_conditions(database):
    _, _, engine, _ = database
    with Session(engine) as db:
        assert new_allocation_allowed(db.get(Resource, 101)), 'Expected behaviour not met: allocation conditions.'
        assert not new_allocation_allowed(db.get(Resource, 102)), 'Expected behaviour not met: allocation conditions.'
        assert not new_allocation_allowed(db.get(Resource, 103)), 'Expected behaviour not met: allocation conditions.'
        assert not new_allocation_allowed(db.get(Resource, 401)), 'Expected behaviour not met: allocation conditions.'

def test_failed_transaction_preserves_state(database):
    _, _, engine, _ = database
    with Session(engine) as db:
        with pytest.raises(RuntimeError):
            with write_transaction(db):
                db.get(Resource, 101).title = 'Uncommitted change'
                db.flush()
                raise RuntimeError('synthetic failure')
    with Session(engine) as db:
        assert db.get(Resource, 101).title == 'Portable projector', 'Expected behaviour not met: failed transaction preserves state.'

def test_reset_preserves_old_database_on_failure(database):
    path, _, engine, cipher = database
    original = path.read_bytes()
    def fail(_):
        raise RuntimeError('synthetic seed failure')
    with pytest.raises(RuntimeError):
        initialise_database(path, cipher, NOW, fail)
    assert path.read_bytes() == original, 'Expected behaviour not met: reset preserves old database on failure.'

def test_reset_invalidates_existing_account_generations(database):
    path, _, engine, cipher = database
    with Session(engine) as db:
        old = {user.id: user.session_version for user in db.scalars(select(User))}
    engine.dispose()
    initialise_database(path, cipher, NOW, lambda _: 'test-only-password-placeholder')
    fresh = make_engine(path)
    try:
        with Session(fresh) as db:
            new = {user.id: user.session_version for user in db.scalars(select(User))}
            assert old.keys() == new.keys(), 'Expected behaviour not met: reset invalidates existing account generations.'
            assert all(old[uid] != new[uid] for uid in old), 'Expected behaviour not met: reset invalidates existing account generations.'
    finally:
        fresh.dispose()

def test_missing_key_not_regenerated_for_existing_database(database):
    path, private, _, _ = database
    document_key = private / 'document.key'
    original_session = (private / 'session.key').read_bytes()
    document_key.unlink()
    with pytest.raises(OSError):
        initialise_keys(private, database=path)
    assert not document_key.exists(), 'Expected behaviour not met: missing key not regenerated for existing database.'
    assert (private / 'session.key').read_bytes() == original_session, 'Expected behaviour not met: missing key not regenerated for existing database.'

def test_active_login_and_role_pages(app):
    for name in ('member1','resource_manager1','admin1'):
        client, r = login(app,name)
        assert r.status_code == 302, 'Unexpected HTTP response in active login and role pages.'
        for route in ('/dashboard','/profile','/resources','/resources/401'):
            assert client.get(route).status_code == 200, 'Unexpected HTTP response in active login and role pages.'
    _, r = login(app,'disabled1')
    assert r.status_code == 401, 'Unexpected HTTP response in active login and role pages.'

def test_csrf_and_profile_preserve_role(app):
    member, _ = login(app,'member1')
    assert member.post('/profile',data={'full_name':'A','email':'a@example.com'}).status_code == 400, 'Unexpected HTTP response in csrf and profile preserve role.'
    assert post(member,'/profile',{'full_name':'New name','email':'member1@example.com','role':'Administrator','active':'no'}).status_code == 302, 'Unexpected HTTP response in csrf and profile preserve role.'
    with Session(app.extensions['resourcehub_engine']) as db:
        user=db.get(User,1)
        assert user.role == 'Member' and user.active and user.full_name == 'New name', 'Expected behaviour not met: csrf and profile preserve role.'

def test_password_change(app):
    member, _ = login(app,'member1')
    data={'current_password':'wrong','new_password':'DifferentPassword123!'}
    assert post(member,'/profile/password',data).status_code == 400, 'Unexpected HTTP response in password change.'
    data['current_password']='Training123!'
    assert post(member,'/profile/password',data).status_code == 302, 'Unexpected HTTP response in password change.'
    assert login(app,'member1')[1].status_code == 401, 'Unexpected HTTP response in password change.'
    assert login(app,'member1','DifferentPassword123!')[1].status_code == 302, 'Unexpected HTTP response in password change.'

def test_document_read_scope(app):
    for name, rid, expected in [('member1',401,200),('member2',401,403),('member3',403,403),('resource_manager1',403,200),('resource_manager2',401,403),('admin1',401,403),('member1',402,403)]:
        client,_=login(app,name)
        r=client.get(f'/documents/{rid}')
        assert r.status_code==expected, 'Unexpected HTTP response in document read scope.'
        if expected!=200:
            assert b'Fictional confidential' not in r.data, 'Expected behaviour not met: document read scope.'

def test_document_replace_and_revoke(app):
    resource_manager,_=login(app,'resource_manager1')
    member,_=login(app,'member1')
    assert resource_manager.get('/documents/401/manage').status_code==200, 'Unexpected HTTP response in document replace and revoke.'
    assert post(resource_manager,'/documents/401/replace',{'content':'Synthetic replacement <tag>'}).status_code==302, 'Unexpected HTTP response in document replace and revoke.'
    r=member.get('/documents/401')
    assert b'Synthetic replacement &lt;tag&gt;' in r.data, 'Expected behaviour not met: document replace and revoke.'
    assert post(resource_manager,'/documents/401/grants/501/revoke').status_code==302, 'Unexpected HTTP response in document replace and revoke.'
    assert member.get('/documents/401').status_code==403, 'Unexpected HTTP response in document replace and revoke.'
    assert post(resource_manager,'/documents/403/replace',{'content':'Replacement denied'}).status_code==409, 'Unexpected HTTP response in document replace and revoke.'

def test_resource_create_and_scope(app):
    admin,_=login(app,'admin1')
    member,_=login(app,'member1')
    data={'code':'DO-NEW','title':'New report','description':'Metadata','category':'Document','resource_manager_id':'4'}
    assert post(member,'/resources/new',data).status_code==403, 'Unexpected HTTP response in resource create and scope.'
    r=post(admin,'/resources/new',data)
    assert r.status_code==302, 'Unexpected HTTP response in resource create and scope.'
    rid=int(r.headers['Location'].rsplit('/',1)[1])
    assert admin.get(f'/documents/{rid}').status_code==403, 'Unexpected HTTP response in resource create and scope.'
    with Session(app.extensions['resourcehub_engine']) as db:
        assert db.get(Document,rid) is not None, 'Expected behaviour not met: resource create and scope.'

def test_resource_condition_and_retirement(app):
    resource_manager, _ = login(app, 'resource_manager1')
    admin, _ = login(app, 'admin1')
    assert post(resource_manager, '/resources/102/condition', {'maintenance':'no'}).status_code == 403, 'Unexpected HTTP response in resource condition and retirement.'
    assert post(resource_manager, '/resources/101/condition', {'maintenance':'yes'}).status_code == 302, 'Unexpected HTTP response in resource condition and retirement.'
    assert post(admin, '/resources/101/retire').status_code == 302, 'Unexpected HTTP response in resource condition and retirement.'
    assert post(resource_manager, '/resources/101/condition', {'maintenance':'no'}).status_code == 409, 'Unexpected HTTP response in resource condition and retirement.'
    with Session(app.extensions['resourcehub_engine']) as db:
        resource = db.get(Resource, 101)
        assert resource.retired and resource.maintenance, 'Expected behaviour not met: resource condition and retirement.'

