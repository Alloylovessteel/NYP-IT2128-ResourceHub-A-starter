"""Purpose-designed fictional data; reset with a separately generated key."""
from sqlalchemy.orm import Session
from .models import Base, User, Resource, Document, DocumentGrant
from .crypto import store_content
from .db import make_engine
from .loans import seed_loans

DEMO_PASSWORD = "Training123!"


def populate(db, cipher, now, password_hasher):
    accounts = [
        (1, "member1", "Alicia Ng", "Member", True),
        (2, "member2", "Benjamin Koh", "Member", True),
        (3, "member3", "Cheryl Tan", "Member", True),
        (4, "resource_manager1", "Dev Anand", "Resource Manager", True),
        (5, "resource_manager2", "Evelyn Lim", "Resource Manager", True),
        (6, "admin1", "Farah Lee", "Administrator", True),
        (7, "admin2", "Gavin Ong", "Administrator", True),
        (8, "disabled1", "Hana Teo", "Member", False),
    ]
    for uid, name, full, role, active in accounts:
        db.add(User(id=uid, username=name, full_name=full, role=role, active=active,
                    email=f"{name}@resourcehub.example", password_hash=password_hasher(DEMO_PASSWORD)))
    db.flush()
    rows = [
        (101, "EQ-101", "Portable projector", "Equipment", 4, False, False),
        (102, "EQ-102", "Digital camera", "Equipment", 5, False, True),
        (103, "EQ-103", "Archived laptop", "Equipment", 4, True, False),
        (201, "FA-201", "Meeting room A", "Facility", 4, False, False),
        (202, "FA-202", "Training room B", "Facility", 5, False, False),
        (301, "RE-301", "Specialist imaging station", "Restricted", 5, False, False),
        (302, "RE-302", "Workshop equipment", "Restricted", 4, False, False),
        (401, "DO-401", "Inspection report", "Document", 4, False, False),
        (402, "DO-402", "Restricted operating guide", "Document", 5, False, False),
        (403, "DO-403", "Archived procedure", "Document", 4, True, False),
        (404, "DO-404", "New procedure", "Document", 5, False, False),
    ]
    for rid, code, title, category, resource_manager, retired, maintenance in rows:
        db.add(Resource(id=rid, code=code, title=title, description=f"Fictional resource: {title}.",
                        category=category, resource_manager_id=resource_manager, retired=retired, maintenance=maintenance))
    db.flush()
    for rid, content in [(401, "Fictional confidential inspection: station A requires internal calibration."),
                         (402, "Fictional confidential guide: follow supervisor-approved settings."),
                         (403, "Fictional archived confidential procedure."), (404, None)]:
        db.add(Document(resource_id=rid, ciphertext=store_content(cipher, rid, content) if content else None))
    db.flush()
    # One current, one expired, one revoked and one otherwise-valid retired grant.
    for gid, rid, member, resource_manager, start, end, revoked in [
        (501, 401, 1, 4, now - 3600, now + 14 * 86400, None),
        (502, 401, 2, 4, now - 86400 * 2, now - 3600, None),
        (503, 402, 1, 5, now - 7200, now + 86400, now - 3600),
        (504, 403, 3, 4, now - 3600, now + 86400, None),
    ]:
        db.add(DocumentGrant(id=gid, resource_id=rid, member_id=member, granted_by=resource_manager,
                             granted_at=start, expires_at=end, revoked_at=revoked))


def initialise_database(database, cipher, now, password_hasher):
    """Build in a new file, replacing the old practice DB only after success."""
    import os
    import tempfile
    from pathlib import Path
    destination = Path(database)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, path = tempfile.mkstemp(prefix="resourcehub-reset-", suffix=".db", dir=destination.parent)
    os.close(fd)
    engine = make_engine(path)
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db, db.begin():
            populate(db, cipher, now, password_hasher)
            seed_loans(db, now)
        engine.dispose()
        os.replace(path, destination)
    finally:
        engine.dispose()
        Path(path).unlink(missing_ok=True)
