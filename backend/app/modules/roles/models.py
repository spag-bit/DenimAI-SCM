import uuid
from typing import TYPE_CHECKING

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

from app.models.base import TenantModel

if TYPE_CHECKING:
    from app.modules.users.models import User


class Role(TenantModel, table=True):
    """
    Role model for RBAC.
    Roles are tenant-scoped and define module access permissions.
    """

    __tablename__ = "role"
    __table_args__ = (
        UniqueConstraint("tenant_id", "name", name="uq_role_tenant_name"),
    )

    name: str = Field(max_length=100, nullable=False, index=True)
    description: str | None = Field(default=None, max_length=500)
    is_default: bool = Field(default=False, nullable=False)

    # Relationships
    permissions: list["RolePermission"] = Relationship(
        back_populates="role", cascade_delete=True
    )
    users: list["User"] = Relationship(back_populates="role")


class RolePermission(SQLModel, table=True):
    """
    Association table for Role-Module permissions.
    Each record represents a role's access to a specific module.
    """

    __tablename__ = "role_permission"
    __table_args__ = (
        UniqueConstraint("role_id", "module_name", name="uq_roleperm_role_module"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    role_id: uuid.UUID = Field(foreign_key="role.id", nullable=False, index=True)
    module_name: str = Field(max_length=50, nullable=False)
    has_access: bool = Field(default=False, nullable=False)

    # Relationships
    role: Role = Relationship(back_populates="permissions")
