from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for
from sqlalchemy import select
from ..auth import login_required, role_required, authorised_write
from ..db import get_db
from ..models import Resource, User
from ..loans import Loan, LoanError, request_loan, transition, loan_pair, may_view, operational_equipment
from ..validation import InvalidInput, identifier, future_timestamp, current_time, format_timestamp

bp = Blueprint('loans', __name__, url_prefix='/loans')

def now():
    return current_time(current_app.config['CLOCK'])


@bp.get('')
@login_required
def index():
    actor = g.current_user
    db = get_db()
    query = select(Loan, Resource, User).join(Resource, Resource.id == Loan.resource_id).join(User, User.id == Loan.member_id)
    if actor.role == 'Member':
        query = query.where(Loan.member_id == actor.id)
    elif actor.role == 'Resource Manager':
        query = query.where(Resource.resource_manager_id == actor.id)
    else:
        abort(403)
    rows = db.execute(query.order_by(Loan.id.desc())).all()
    available = db.scalars(select(Resource).where(Resource.category == 'Equipment', Resource.retired.is_(False), Resource.maintenance.is_(False)).order_by(Resource.code)).all() if actor.role == 'Member' else []
    return render_template('loans.html', rows=rows, equipment=available, now=now(), format_timestamp=format_timestamp)


@bp.get('/<int:loan_id>')
@login_required
def detail(loan_id):
    db = get_db()
    try:
        loan, resource = loan_pair(db, loan_id)
        if not may_view(g.current_user, loan, resource):
            abort(403)
    except LoanError as e:
        abort(e.status)
    return render_template('loan_detail.html', loan=loan, resource=resource,
                           borrower=db.get(User,loan.member_id), now=now(),
                           operational=operational_equipment(resource), format_timestamp=format_timestamp)


@bp.post('/request')
@role_required('Member')
def create():
    try:
        rid = identifier(request.form.get('resource_id'))
        with authorised_write('Member') as (db, actor):
            when = now()
            start = future_timestamp(request.form.get('start_at'), when)
            end = future_timestamp(request.form.get('due_at'), when)
            loan = request_loan(db, actor, rid, start, end, when)
            lid = loan.id
        flash('Loan request submitted.')
        return redirect(url_for('loans.detail', loan_id=lid))
    except InvalidInput as e:
        return render_template('error.html',message=str(e)),400
    except LoanError as e:
        return render_template('error.html',message=str(e)),e.status


@bp.post('/<int:loan_id>/<action>')
@login_required
def change(loan_id, action):
    try:
        with authorised_write() as (db, actor):
            when = now()
            transition(db, actor, loan_id, action, when)
        flash('Loan updated.')
        return redirect(url_for('loans.detail',loan_id=loan_id))
    except InvalidInput as e:
        return render_template('error.html',message=str(e)),400
    except LoanError as e:
        return render_template('error.html',message=str(e)),e.status
