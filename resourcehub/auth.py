"""Session, current account and request-integrity checks."""
import secrets
import hmac
from contextlib import contextmanager
from functools import wraps
from flask import abort, current_app, g, redirect, request, session, url_for
from sqlalchemy.orm import Session
from .db import get_db, write_transaction
from .models import User


def load_current_user():
    g.current_user = None
    uid = session.get("user_id")
    if uid is None:
        return
    user = get_db().get(User, uid)
    if user is None or not user.active or session.get("version") != user.session_version:
        session.clear()
        return
    g.current_user = user


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


def require_csrf():
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        expected = session.get("csrf", "")
        supplied = request.form.get("_csrf", "")
        if not expected or not supplied or not hmac.compare_digest(expected.encode(), supplied.encode()):
            abort(400)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.current_user is None:
            return redirect(url_for("main.login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(role):
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.current_user.role != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


@contextmanager
def authorised_write(role=None):
    # Re-read actor under the write reservation, not from the earlier
    # request-scoped read session or any client-supplied identity/role.
    with Session(current_app.extensions["resourcehub_engine"], expire_on_commit=False) as db:
        with write_transaction(db):
            actor = db.get(User, session.get("user_id"))
            if (not actor or not actor.active or session.get("version") != actor.session_version
                    or (role is not None and actor.role != role)):
                abort(403)
            yield db, actor
