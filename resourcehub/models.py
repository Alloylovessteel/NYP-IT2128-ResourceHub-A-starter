"""Plain SQLAlchemy ORM models shared by the four future variations."""
import secrets
from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

ROLES = ("Member", "Resource Manager", "Administrator")
CATEGORIES = ("Equipment", "Facility", "Restricted", "Document")

def new_session_version():
    """Fresh per-account generation, including after a database reset."""
    return secrets.randbits(62)


class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('Member','Resource Manager','Administrator')"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(40), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    full_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254))
    role: Mapped[str] = mapped_column(String(20))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    session_version: Mapped[int] = mapped_column(Integer, default=new_session_version)

class Resource(Base):
    __tablename__ = "resources"
    __table_args__ = (CheckConstraint("category IN ('Equipment','Facility','Restricted','Document')"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)
    title: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(20))
    resource_manager_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    retired: Mapped[bool] = mapped_column(Boolean, default=False)
    maintenance: Mapped[bool] = mapped_column(Boolean, default=False)

class Document(Base):
    __tablename__ = "documents"
    # The resource owns the logical document identity; no separate version system.
    resource_id: Mapped[int] = mapped_column(ForeignKey("resources.id"), primary_key=True)
    ciphertext: Mapped[str | None] = mapped_column(Text, nullable=True)

class DocumentGrant(Base):
    __tablename__ = "document_grants"
    __table_args__ = (CheckConstraint("expires_at > granted_at"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey("documents.resource_id"), index=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    granted_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    granted_at: Mapped[int] = mapped_column(Integer)
    expires_at: Mapped[int] = mapped_column(Integer)
    revoked_at: Mapped[int | None] = mapped_column(Integer, nullable=True)
