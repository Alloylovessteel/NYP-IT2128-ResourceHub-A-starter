from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from sqlalchemy import select
from werkzeug.security import check_password_hash, generate_password_hash
from ..auth import login_required, authorised_write
from ..db import get_db
from ..models import User, Resource, DocumentGrant, new_session_version
from ..validation import InvalidInput, text_value, email, password

bp = Blueprint("main", __name__)

@bp.get("/")
def index():
    return redirect(url_for("main.dashboard" if g.current_user else "main.login"))

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form.get("username", "").strip().lower()
        supplied = request.form.get("password", "")
        user = get_db().scalar(select(User).where(User.username == name)) if len(name) <= 40 else None
        if (user is None or not user.active or len(supplied) > 128
                or not check_password_hash(user.password_hash, supplied)):
            return render_template("login.html", message="Invalid username or password."), 401
        session.clear()
        session["user_id"] = user.id
        session["version"] = user.session_version
        return redirect(url_for("main.dashboard"))
    return render_template("login.html")

@bp.post("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("main.login"))

@bp.get("/dashboard")
@login_required
def dashboard():
    user = g.current_user
    db = get_db()
    resources, grants = [], []
    if user.role == "Resource Manager":
        resources = db.scalars(select(Resource).where(Resource.resource_manager_id == user.id).order_by(Resource.code)).all()
    elif user.role == "Member":
        grants = db.execute(select(DocumentGrant, Resource).join(Resource, Resource.id == DocumentGrant.resource_id)
                            .where(DocumentGrant.member_id == user.id).order_by(DocumentGrant.id.desc())).all()
    elif user.role == "Administrator":
        resources = db.scalars(select(Resource).order_by(Resource.code)).all()
    return render_template("dashboard.html", resources=resources, grants=grants)

@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        try:
            name = text_value(request.form.get("full_name"), label="name", maximum=100)
            address = email(request.form.get("email"))
            with authorised_write() as (db, actor):
                actor.full_name = name
                actor.email = address
            flash("Profile updated.")
            return redirect(url_for("main.profile"))
        except InvalidInput as error:
            flash(str(error))
            return render_template("profile.html"), 400
    return render_template("profile.html")

@bp.post("/profile/password")
@login_required
def change_password():
    try:
        new = request.form.get("new_password", "")
        if not new or len(new) > 128 or "\x00" in new:
            raise InvalidInput("Invalid password.")
        old = request.form.get("current_password", "")
        if len(old) > 128:
            abort(400)
        with authorised_write() as (db, actor):
            if not check_password_hash(actor.password_hash, old):
                raise InvalidInput("Current password is incorrect.")
            actor.password_hash = generate_password_hash(new, method="scrypt")
            actor.session_version = new_session_version()
        session.clear()
        flash("Password changed. Sign in again.")
        return redirect(url_for("main.login"))
    except InvalidInput as error:
        flash(str(error))
        return render_template("profile.html"), 400
