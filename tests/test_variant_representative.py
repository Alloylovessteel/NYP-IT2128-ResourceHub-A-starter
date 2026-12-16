"""Representative equipment loan checks; not exhaustive."""
from sqlalchemy.orm import Session
from resourcehub.loans import Loan, LoanError, request_loan, transition
from resourcehub.models import User
from resourcehub.db import write_transaction
from .conftest import NOW

DAY = 86400


def test_A_confirmed_period_conflict(database):
    _, _, engine, _ = database
    with Session(engine) as db, write_transaction(db):
        lid = request_loan(db, db.get(User, 1), 101, NOW + 3 * DAY, NOW + 4 * DAY, NOW).id
    try:
        with Session(engine) as db, write_transaction(db):
            transition(db, db.get(User, 4), lid, 'approve', NOW)
    except LoanError:
        pass
    with Session(engine) as db:
        assert db.get(Loan, lid).status == 'Pending', (
            'A: A conflicting approval must leave the loan request pending.'
        )


def test_A_current_borrower_eligibility(database):
    _, _, engine, _ = database
    with Session(engine) as db, write_transaction(db):
        db.get(User, 3).active = False
    try:
        with Session(engine) as db, write_transaction(db):
            transition(db, db.get(User, 4), 603, 'approve', NOW)
    except LoanError:
        pass
    with Session(engine) as db:
        assert db.get(Loan, 603).status == 'Pending', (
            'A: Approval for an ineligible borrower must leave the request pending.'
        )
