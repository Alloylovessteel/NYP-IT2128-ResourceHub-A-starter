from pathlib import Path
from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for
from sqlalchemy import select
from cryptography.fernet import InvalidToken
from ..auth import login_required, role_required, authorised_write
from ..db import get_db
from ..models import User, Resource, Document, DocumentGrant
from ..policies import may_read_document, may_manage_document, valid_grant
from ..crypto import load_document_cipher, store_content, restore_content
from ..validation import InvalidInput, text_value, identifier, future_timestamp, current_time, format_timestamp

bp = Blueprint("documents", __name__, url_prefix="/documents")

def now():
    return current_time(current_app.config["CLOCK"])


def document_pair(db, resource_id):
    resource = db.get(Resource, resource_id)
    document = db.get(Document, resource_id)
    if resource is None or document is None or resource.category != "Document":
        abort(404)
    return resource, document


def cipher():
    try:
        return load_document_cipher(Path(current_app.config["PRIVATE_DIR"]))
    except (OSError, ValueError):
        current_app.logger.error("Document protection key unavailable.")
        abort(503)

@bp.get("/<int:resource_id>")
@login_required
def read(resource_id):
    db = get_db()
    resource, document = document_pair(db, resource_id)
    if not may_read_document(db, g.current_user, resource, now()):
        abort(403)
    if document.ciphertext is None:
        abort(404)
    try:
        content = restore_content(cipher(), resource.id, document.ciphertext)
    except InvalidToken:
        current_app.logger.warning("Document integrity validation failed for resource %s", resource.id)
        abort(503)
    return render_template("document_read.html", resource=resource, content=content)

@bp.get("/<int:resource_id>/manage")
@role_required("Resource Manager")
def manage(resource_id):
    db = get_db()
    resource, document = document_pair(db, resource_id)
    if not may_manage_document(g.current_user, resource, allow_retired=True):
        abort(403)
    members = db.scalars(select(User).where(User.role == "Member", User.active.is_(True)).order_by(User.username)).all()
    grants = db.execute(select(DocumentGrant, User).join(User, User.id == DocumentGrant.member_id)
                        .where(DocumentGrant.resource_id == resource_id).order_by(DocumentGrant.id.desc())).all()
    return render_template("document_manage.html", resource=resource, has_content=document.ciphertext is not None,
                           grants=grants, members=members, now=now(), format_timestamp=format_timestamp)

@bp.post("/<int:resource_id>/replace")
@role_required("Resource Manager")
def replace(resource_id):
    try:
        # Preserve submitted text exactly; validation is separate from transformation.
        content = request.form.get("content", "")
        text_value(content, label="document content", maximum=20000)
        if len(content) > 20000 or "\x00" in content:
            raise InvalidInput("Invalid document content.")
        with authorised_write("Resource Manager") as (db, actor):
            resource, document = document_pair(db, resource_id)
            if not may_manage_document(actor, resource, allow_retired=True):
                abort(403)
            if resource.retired:
                abort(409)
            token = store_content(cipher(), resource.id, content)
            document.ciphertext = token
        flash("Confidential contents saved.")
        return redirect(url_for("documents.manage", resource_id=resource_id))
    except InvalidInput:
        abort(400)

@bp.post("/<int:resource_id>/grant")
@role_required("Resource Manager")
def grant(resource_id):
    try:
        member_id = identifier(request.form.get("member_id"))
        with authorised_write("Resource Manager") as (db, actor):
            resource, document = document_pair(db, resource_id)
            if not may_manage_document(actor, resource, allow_retired=True):
                abort(403)
            if resource.retired:
                abort(409)
            member = db.get(User, member_id)
            if not member or not member.active or member.role != "Member":
                abort(409)
            when = now()
            expires = future_timestamp(request.form.get("expires_at"), when)
            if valid_grant(db, resource.id, member.id, when):
                abort(409)
            db.add(DocumentGrant(resource_id=resource.id, member_id=member.id, granted_by=actor.id,
                                 granted_at=when, expires_at=expires, revoked_at=None))
        flash("Access granted.")
        return redirect(url_for("documents.manage", resource_id=resource_id))
    except InvalidInput:
        abort(400)

@bp.post("/<int:resource_id>/grants/<int:grant_id>/revoke")
@role_required("Resource Manager")
def revoke(resource_id, grant_id):
    with authorised_write("Resource Manager") as (db, actor):
        resource, _ = document_pair(db, resource_id)
        if not may_manage_document(actor, resource, allow_retired=True):
            abort(403)
        grant = db.get(DocumentGrant, grant_id)
        if grant is None or grant.resource_id != resource_id:
            abort(404)
        if grant.revoked_at is None:
            grant.revoked_at = now()
    flash("Access revoked.")
    return redirect(url_for("documents.manage", resource_id=resource_id))
