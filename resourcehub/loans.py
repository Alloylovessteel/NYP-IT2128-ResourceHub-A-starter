"""Equipment allocation and possession.
All changes run inside the common fresh write transaction.
"""
from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, select
from sqlalchemy.orm import Mapped, mapped_column
from .models import Base, Resource, User
from .policies import assigned_resource_manager, new_allocation_allowed


class Loan(Base):
    __tablename__ = 'loans'
    __table_args__ = (
        CheckConstraint("status IN ('Pending','Approved','On loan','Returned','Rejected','Cancelled')"),
        CheckConstraint('due_at > start_at'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey('resources.id'), index=True)
    member_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    start_at: Mapped[int] = mapped_column(Integer)
    due_at: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default='Pending')
    issued_at: Mapped[int | None] = mapped_column(Integer, nullable=True)
    returned_at: Mapped[int | None] = mapped_column(Integer, nullable=True)


class LoanError(ValueError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def require(condition, status=409, message='The loan operation conflicts with current state.'):
    if not condition:
        raise LoanError(status, message)


def active_member(actor):
    return bool(actor and actor.active and actor.role == 'Member')


def operational_equipment(resource):
    return bool(resource and resource.category == 'Equipment' and new_allocation_allowed(resource))


def equipment(db, rid):
    resource = db.get(Resource, rid)
    require(resource and resource.category == 'Equipment', 404, 'Equipment record unavailable.')
    return resource


def loan_pair(db, loan_id):
    loan = db.get(Loan, loan_id)
    require(loan is not None, 404, 'Loan record unavailable.')
    return loan, equipment(db, loan.resource_id)


def may_view(actor, loan, resource):
    return bool(actor and actor.active and (
        (actor.role == 'Member' and loan.member_id == actor.id) or assigned_resource_manager(actor, resource)))



def outstanding_possession(db, rid):
    return db.scalar(select(Loan.id).where(Loan.resource_id == rid, Loan.status == 'On loan').limit(1)) is not None


def request_loan(db, actor, rid, start, end, now):
    require(active_member(actor), 403, 'Member access required.')
    resource = equipment(db, rid)
    require(start > now and end > start, 400, 'Enter a valid future loan period.')
    require(operational_equipment(resource), message='Equipment is not available for new requests.')
    loan = Loan(resource_id=rid, member_id=actor.id, start_at=start, due_at=end, status='Pending')
    db.add(loan)
    db.flush()
    return loan


def transition(db, actor, loan_id, action, now):
    loan, resource = loan_pair(db, loan_id)
    require(may_view(actor, loan, resource), 403, 'Loan operation not authorised.')
    member = actor.role == 'Member'
    if action == 'cancel':
        require((member and loan.status == 'Pending') or
                (not member and loan.status == 'Approved'))
        loan.status = 'Cancelled'
    elif action == 'approve':
        require(not member, 403, 'Resource Manager access required.')
        require(loan.status == 'Pending' and now < loan.start_at)
        require(operational_equipment(resource))
        loan.status = 'Approved'
    elif action == 'reject':
        require(not member, 403, 'Resource Manager access required.')
        require(loan.status == 'Pending')
        loan.status = 'Rejected'
    elif action == 'issue':
        require(not member, 403, 'Resource Manager access required.')
        require(loan.status == 'Approved' and loan.start_at <= now < loan.due_at)
        require(operational_equipment(resource) and active_member(db.get(User, loan.member_id)))
        require(not outstanding_possession(db, resource.id), message='Equipment has not been returned from an earlier loan.')
        loan.status, loan.issued_at = 'On loan', now
    elif action == 'return':
        require(not member, 403, 'Resource Manager access required.')
        require(loan.status == 'On loan')
        loan.status, loan.returned_at = 'Returned', now
    else:
        raise LoanError(400, 'Unknown loan action.')
    return loan


def seed_loans(db, now):
    # Relative synthetic periods; original common catalogue and account IDs retained.
    day = 86400
    for lid, rid, member, start, end, status, issued, returned in [
        (601,101,1,-day,day,'On loan',-day,None),
        (602,101,2,3*day,4*day,'Approved',None,None),
        (603,101,3,5*day,6*day,'Pending',None,None),
        (604,101,2,-3*day,-2*day,'Approved',None,None),
        (605,103,3,-4*day,-day,'On loan',-4*day,None),
        (606,102,2,-6*day,-5*day,'Returned',-6*day,-5*day),
        (607,102,1,-3600,day,'Approved',None,None),
    ]:
        db.add(Loan(id=lid, resource_id=rid, member_id=member,
                    start_at=now+start,due_at=now+end,status=status,
                    issued_at=None if issued is None else now+issued,
                    returned_at=None if returned is None else now+returned))
