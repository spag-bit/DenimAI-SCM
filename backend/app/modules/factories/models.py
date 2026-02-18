"""
Factory model module.

IMPORTANT: This module intentionally does NOT import from app.models or app.models.base.
Doing so would trigger app/models/__init__.py, which imports users/models.py,
which imports UserFactory from this module — creating a circular import.

Instead, TenantModel's fields (id, tenant_id, created_at, updated_at) are inlined
directly in the Factory class, following the exact same structure as TenantModel.
"""
import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

from app.modules.factories.association import UserFactory  # noqa: F401 (re-exported)

if TYPE_CHECKING:
    from app.modules.users.models import User


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


class Factory(SQLModel, table=True):
    """
    Factory model for tenant-scoped factory hierarchy.
    Each tenant can have multiple factories.
    Factory status: ACTIVE (default), MAINTENANCE, INACTIVE.

    Fields mirror TenantModel (id + tenant_id + timestamps) inlined to avoid
    circular imports via app.models.__init__.
    """

    __tablename__ = "factory"
    __table_args__ = (
        UniqueConstraint("tenant_id", "name", name="uq_factory_tenant_name"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    tenant_id: uuid.UUID = Field(
        foreign_key="tenant.id",
        index=True,
        nullable=False,
    )
    created_at: datetime = Field(
        default_factory=_now_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    updated_at: datetime = Field(
        default_factory=_now_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
        sa_column_kwargs={"onupdate": _now_utc},
    )
    name: str = Field(max_length=200, nullable=False)
    status: str = Field(default="ACTIVE", max_length=20, nullable=False)

    # Relationships
    users: list["User"] = Relationship(
        back_populates="factories", link_model=UserFactory
    )
