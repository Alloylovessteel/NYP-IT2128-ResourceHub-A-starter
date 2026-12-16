from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import select, func
from werkzeug.security import generate_password_hash
from ..auth import authorised_write, role_required
from ..db import get_db
from ..models import User, ROLES, new_session_version
from ..policies import has_assignments
from ..validation import InvalidInput, text_value, email, password, username, choice

bp = Blueprint("accounts", __name__, url_prefix="/accounts")

@bp.get("")
@role_required("Administrator")
def index():
    users = get_db().scalars(select(User).order_by(User.username)).all()
    return render_template("accounts.html", users=users, roles=ROLES)

@bp.post("/new")
@role_required("Administrator")
def create():
    try:
        name = username(request.form.get("username"))
        full = text_value(request.form.get("full_name"), label="name", maximum=100)
        address = email(request.form.get("email"))
        role = choice(request.form.get("role"), ROLES, "role")
        hashed = generate_password_hash(password(request.form.get("password")), method="scrypt")
        with authorised_write("Administrator") as (db, actor):
            if db.scalar(select(User.id).where(User.username == name)) is not None:
                abort(409)
            db.add(User(username=name, full_name=full, email=address, role=role, active=True,
                        password_hash=hashed))
        flash("Account created.")
        return redirect(url_for("accounts.index"))
    except InvalidInput as error:
        flash(str(error))
        return redirect(url_for("accounts.index")), 303

@bp.post("/<int:user_id>/status")
@role_required("Administrator")
def update_status(user_id):
    try:
        role = choice(request.form.get("role"), ROLES, "role")
        active = choice(request.form.get("active"), ("yes", "no"), "account status") == "yes"
        with authorised_write("Administrator") as (db, actor):
            user = db.get(User, user_id)
            if user is None:
                abort(404)
            if user.role == "Resource Manager" and not active and has_assignments(db, user.id):
                abort(409)
            if user.role == "Administrator" and user.active and (not active or role != "Administrator"):
                count = db.scalar(select(func.count(User.id)).where(User.role == "Administrator", User.active.is_(True)))
                if count <= 1:
                    abort(409)
            if user.active and not active:
                # Invalidate pre-disable sessions even if later re-enabled.
                user.session_version = new_session_version()
            user.role, user.active = role, active
        flash("Account permissions updated.")
        return redirect(url_for("accounts.index"))
    except InvalidInput:
        abort(400)
