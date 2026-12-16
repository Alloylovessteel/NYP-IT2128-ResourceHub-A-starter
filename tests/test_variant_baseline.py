"""Equipment loan baseline verification."""
from sqlalchemy.orm import Session
from resourcehub.loans import Loan, request_loan, transition
from resourcehub.models import User
from resourcehub.db import write_transaction
from .conftest import NOW, login, post

DAY = 86400


def test_A_existing_request_approval_and_cancel(database):
    _, _, engine, _ = database
    with Session(engine) as db, write_transaction(db):
        row = request_loan(db, db.get(User, 1), 101, NOW + 7 * DAY, NOW + 8 * DAY, NOW)
        lid = row.id
        assert row.status == 'Pending', 'Expected behaviour not met: A existing request approval and cancel.'
    with Session(engine) as db, write_transaction(db):
        transition(db, db.get(User, 4), lid, 'approve', NOW)
    with Session(engine) as db, write_transaction(db):
        assert db.get(Loan, lid).status == 'Approved', 'Expected behaviour not met: A existing request approval and cancel.'
        transition(db, db.get(User, 4), lid, 'cancel', NOW)
    with Session(engine) as db:
        assert db.get(Loan, lid).status == 'Cancelled', 'Expected behaviour not met: A existing request approval and cancel.'


def test_A_existing_return_of_retired_equipment(database):
    _, _, engine, _ = database
    with Session(engine) as db, write_transaction(db):
        transition(db, db.get(User, 4), 605, 'return', NOW)
    with Session(engine) as db:
        row = db.get(Loan, 605)
        assert row.status == 'Returned' and row.returned_at == NOW, 'Expected behaviour not met: A existing return of retired equipment.'


def test_A_loan_navigation_and_scope(app):
    member, _ = login(app, 'member1')
    resource_manager, _ = login(app, 'resource_manager1')
    admin, _ = login(app, 'admin1')
    assert member.get('/loans').status_code == 200, 'Unexpected HTTP response in A loan navigation and scope.'
    assert member.get('/loans/601').status_code == 200, 'Unexpected HTTP response in A loan navigation and scope.'
    assert 400 <= member.get('/loans/602').status_code < 500, 'Unexpected HTTP response in A loan navigation and scope.'
    assert resource_manager.get('/loans/601').status_code == 200, 'Unexpected HTTP response in A loan navigation and scope.'
    assert 400 <= resource_manager.get('/loans/606').status_code < 500, 'Unexpected HTTP response in A loan navigation and scope.'
    assert 400 <= admin.get('/loans').status_code < 500, 'Unexpected HTTP response in A loan navigation and scope.'


def test_A_existing_issue_and_return(app):
    resource_manager, _ = login(app, 'resource_manager2')
    assert post(resource_manager, '/resources/102/condition', {'maintenance': 'no'}).status_code == 302, 'Unexpected HTTP response in A existing issue and return.'
    assert post(resource_manager, '/loans/607/issue').status_code == 302, 'Unexpected HTTP response in A existing issue and return.'
    assert post(resource_manager, '/loans/607/return').status_code == 302, 'Unexpected HTTP response in A existing issue and return.'
    with Session(app.extensions['resourcehub_engine']) as db:
        row = db.get(Loan, 607)
        assert row.status == 'Returned' and row.issued_at is not None and row.returned_at is not None, 'Expected behaviour not met: A existing issue and return.'
