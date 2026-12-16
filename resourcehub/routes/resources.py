from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy import select, or_
from ..auth import login_required, role_required, authorised_write
from ..db import get_db
from ..models import User, Resource, Document, CATEGORIES
from ..policies import active_resource_manager, assigned_resource_manager
from ..validation import InvalidInput, text_value, identifier, choice

bp = Blueprint("resources", __name__, url_prefix="/resources")

@bp.get("")
@login_required
def index():
    try:
        search = text_value(request.args.get("q"), label="search", maximum=100, required=False)
    except InvalidInput:
        abort(400)
    query = select(Resource).order_by(Resource.code)
    if search:
        query = query.where(or_(Resource.code.contains(search, autoescape=True),
                                Resource.title.contains(search, autoescape=True)))
    db = get_db()
    rows = db.scalars(query).all()
    resource_managers = db.scalars(select(User).where(User.role == "Resource Manager", User.active.is_(True)).order_by(User.username)).all()
    return render_template("resources.html", resources=rows, resource_managers=resource_managers, categories=CATEGORIES, q=search)

@bp.get("/<int:resource_id>")
@login_required
def detail(resource_id):
    db = get_db()
    resource = db.get(Resource, resource_id)
    if not resource:
        abort(404)
    resource_managers = db.scalars(select(User).where(User.role == "Resource Manager", User.active.is_(True))).all()
    assigned = assigned_resource_manager(g.current_user, resource)
    return render_template("resource.html", resource=resource, resource_managers=resource_managers, assigned=assigned)

@bp.post("/new")
@role_required("Administrator")
def create():
    try:
        code = text_value(request.form.get("code"), label="resource code", maximum=30)
        title = text_value(request.form.get("title"), label="title", maximum=100)
        description = text_value(request.form.get("description"), label="description", maximum=2000, required=False)
        category = choice(request.form.get("category"), CATEGORIES, "category")
        resource_manager_id = identifier(request.form.get("resource_manager_id"))
        with authorised_write("Administrator") as (db, actor):
            if not active_resource_manager(db, resource_manager_id):
                abort(409)
            if db.scalar(select(Resource.id).where(Resource.code == code)) is not None:
                abort(409)
            resource = Resource(code=code, title=title, description=description, category=category,
                                resource_manager_id=resource_manager_id, retired=False, maintenance=False)
            db.add(resource)
            db.flush()
            if category == "Document":
                db.add(Document(resource_id=resource.id, ciphertext=None))
            rid = resource.id
        flash("Resource created.")
        return redirect(url_for("resources.detail", resource_id=rid))
    except InvalidInput:
        abort(400)

@bp.post("/<int:resource_id>/edit")
@role_required("Administrator")
def edit(resource_id):
    try:
        title = text_value(request.form.get("title"), label="title", maximum=100)
        description = text_value(request.form.get("description"), label="description", maximum=2000, required=False)
        resource_manager_id = identifier(request.form.get("resource_manager_id"))
        with authorised_write("Administrator") as (db, actor):
            resource = db.get(Resource, resource_id)
            if not resource:
                abort(404)
            if db.get(User, resource_manager_id) is None:
                abort(409)
            # Logical resource identity and category are not mutable through metadata editing.
            resource.title = title
            resource.description = description
            resource.resource_manager_id = resource_manager_id
        flash("Resource updated.")
        return redirect(url_for("resources.detail", resource_id=resource_id))
    except InvalidInput:
        abort(400)

@bp.post("/<int:resource_id>/retire")
@role_required("Administrator")
def retire(resource_id):
    with authorised_write("Administrator") as (db, actor):
        resource = db.get(Resource, resource_id)
        if not resource:
            abort(404)
        resource.retired = True
    flash("Resource retired. Historical records retained.")
    return redirect(url_for("resources.detail", resource_id=resource_id))

@bp.post("/<int:resource_id>/condition")
@role_required("Resource Manager")
def condition(resource_id):
    try:
        maintenance = choice(request.form.get("maintenance"), ("yes", "no"), "condition") == "yes"
        with authorised_write("Resource Manager") as (db, actor):
            resource = db.get(Resource, resource_id)
            if not resource:
                abort(404)
            if not assigned_resource_manager(actor, resource):
                abort(403)
            if resource.retired or resource.category == "Document":
                abort(409)
            resource.maintenance = maintenance
        flash("Condition updated.")
        return redirect(url_for("resources.detail", resource_id=resource_id))
    except InvalidInput:
        abort(400)
