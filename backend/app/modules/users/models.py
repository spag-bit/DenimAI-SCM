import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from pydantic import EmailStr
from sqlalchemy import DateTime, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

from app.models.base import get_datetime_utc

# UserFactory is imported at runtime (not TYPE_CHECKING) because SQLModel's
# Relationship(link_model=...) requires the actual class reference.
# Import from association module (not factories/models.py) to avoid circular imports.
from app.modules.factories.association import UserFactory  # noqa: E402

if TYPE_CHECKING:
    from app.models import Item
    from app.modules.tenants.models import Tenant
    from app.modules.roles.models import Role
    from app.modules.factories.models import Factory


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

    # Factory assignments (many-to-many via user_factory association table)
    factories: list["Factory"] = Relationship(
        back_populates="users", link_model=UserFactory
    )

    # User's items
    items: list["Item"] = Relationship(back_populates="owner", cascade_delete=True)

    @property
    def role_name(self) -> str | None:
        """Resolve role name from relationship for API serialization."""
        return self.role.name if self.role else None

    @property
    def factory_ids(self) -> list[uuid.UUID]:
        """Resolve factory IDs from relationships for API serialization."""
        return [f.id for f in self.factories]

    @property
    def factory_names(self) -> list[str]:
        """Resolve factory names from relationships for API serialization."""
        return [f.name for f in self.factories]
