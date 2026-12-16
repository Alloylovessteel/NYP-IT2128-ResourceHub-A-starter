"""Supplied representative security verification; not exhaustive."""
from sqlalchemy.orm import Session
from resourcehub.models import User, Resource, Document
from .conftest import login, post


def test_SR_D01_seeded_document_storage(database):
    path, _, engine, _ = database
    with Session(engine) as db:
        value = db.get(Document, 401).ciphertext
        assert value, 'SR-D01: Seeded document content must be present.'
        assert 'Fictional confidential inspection' not in value, (
            'SR-D01: Seeded confidential content must not be stored in plaintext.'
        )
    assert b'Fictional confidential inspection' not in path.read_bytes(), (
        'SR-D01: The database file must not contain the seeded confidential plaintext.'
    )


def test_SR_I05_password_policy(app):
    member, _ = login(app, 'member1')
    response = post(member, '/profile/password', {
        'current_password': 'Training123!', 'new_password': 'short'
    })
    original_login = login(app, 'member1')[1]
    assert original_login.status_code == 302, (
        'SR-I05: Rejecting an invalid replacement must preserve the original password.'
    )
    short_login = login(app, 'member1', 'short')[1]
    assert short_login.status_code == 401, 'SR-I05: The invalid replacement password must not work.'
    assert 200 <= response.status_code < 500, (
        'SR-I05: Reject invalid input without an unexpected server error.'
    )


def test_SR_R03_assignment_eligibility(app):
    admin, _ = login(app, 'admin1')
    engine = app.extensions['resourcehub_engine']
    with Session(engine) as db:
        resource = db.get(Resource, 401)
        before = (resource.title, resource.description, resource.resource_manager_id)
    response = post(admin, '/resources/401/edit', {
        'title': 'Inspection report', 'description': 'Metadata', 'resource_manager_id': '1'
    })
    with Session(engine) as db:
        resource = db.get(Resource, 401)
        after = (resource.title, resource.description, resource.resource_manager_id)
    assert after == before, (
        'SR-R03: Reject an ineligible resource manager without changing the resource record.'
    )
    assert 200 <= response.status_code < 500, (
        'SR-R03: Reject the invalid assignment without an unexpected server error.'
    )


def test_SR_D06_corrupt_content_not_disclosed(app):
    member, _ = login(app, 'member1')
    healthy = member.get('/documents/401')
    assert healthy.status_code == 200 and b'Fictional confidential inspection' in healthy.data, (
        'SR-D06: Confirm the authorised document is readable before testing corrupt content.'
    )
    with Session(app.extensions['resourcehub_engine']) as db, db.begin():
        db.get(Document, 401).ciphertext = 'invalid synthetic stored record'
    response = member.get('/documents/401')
    assert b'invalid synthetic stored record' not in response.data, (
        'SR-D06: Corrupt stored content must not be displayed.'
    )
    assert 400 <= response.status_code < 500 or response.status_code == 503, (
        'SR-D06: Return a controlled rejection (4xx or deliberate 503), not a successful read or unexpected server error.'
    )
