import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from pydantic import EmailStr
from sqlalchemy import DateTime, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

from app.models.base import get_datetime_utc

if TYPE_CHECKING:
    from app.models import Item
    from app.modules.tenants.models import Tenant
    from app.modules.roles.models import Role


class UserBase(SQLModel):
    email: EmailStr = Field(index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)


class User(UserBase, table=True):
    __table_args__ = (
        UniqueConstraint("email", "tenant_id", name="uq_user_email_tenant"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )

    # Multi-tenancy: User belongs to a tenant
    tenant_id: uuid.UUID = Field(
        foreign_key="tenant.id",
        index=True,
        nullable=False,
    )
    tenant: "Tenant" = Relationship(back_populates="users")

    # RBAC: User has a role (nullable for backward compatibility)
    role_id: uuid.UUID | None = Field(
        default=None,
        foreign_key="role.id",
        index=True,
        nullable=True,
    )
    role: Optional["Role"] = Relationship(back_populates="users")

    # User's items
    items: list["Item"] = Relationship(back_populates="owner", cascade_delete=True)

    @property
    def role_name(self) -> str | None:
        """Resolve role name from relationship for API serialization."""
        return self.role.name if self.role else None
