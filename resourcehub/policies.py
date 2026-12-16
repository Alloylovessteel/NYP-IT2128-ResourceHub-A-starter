"""Common business policies; kept independent of Flask for verification."""
from sqlalchemy import select, func
from .models import User, Resource, DocumentGrant


def assigned_resource_manager(actor, resource):
    return bool(actor and actor.active and actor.role == "Resource Manager" and actor.id == resource.resource_manager_id)


def current_admin(actor):
    return bool(actor and actor.active and actor.role == "Administrator")


def active_resource_manager(db, user_id):
    user = db.get(User, user_id)
    return bool(user and user.active and user.role == "Resource Manager")


def has_assignments(db, user_id):
    return bool(db.scalar(select(func.count(Resource.id)).where(Resource.resource_manager_id == user_id)))


def valid_grant(db, resource_id, member_id, now):
    return db.scalar(select(DocumentGrant.id).where(
        DocumentGrant.resource_id == resource_id,
        DocumentGrant.member_id == member_id,
        DocumentGrant.revoked_at.is_(None),
        DocumentGrant.granted_at <= now,
        DocumentGrant.expires_at > now,
    ).limit(1)) is not None


def may_read_document(db, actor, resource, now):
    if not actor or not actor.active or resource.category != "Document":
        return False
    if assigned_resource_manager(actor, resource):
        return True
    return (actor.role == "Member" and not resource.retired
            and valid_grant(db, resource.id, actor.id, now))


def may_manage_document(actor, resource, *, allow_retired=False):
    return (resource.category == "Document" and assigned_resource_manager(actor, resource)
            and (allow_retired or not resource.retired))


def new_allocation_allowed(resource):
    return resource.category != "Document" and not resource.retired and not resource.maintenance
