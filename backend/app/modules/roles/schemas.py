import uuid
from datetime import datetime

from sqlmodel import Field

from app.models.base import CamelModel


class PermissionUpdate(CamelModel):
    """Schema for updating module permissions for a role."""

    module_name: str = Field(max_length=50)
    has_access: bool


class RolePublic(CamelModel):
    """Public schema for Role (without permissions)."""

    id: uuid.UUID
    tenant_id: uuid.UUID
    name: str
    description: str | None = None
    is_default: bool
    created_at: datetime
    updated_at: datetime


class RolePermissionPublic(CamelModel):
    """Public schema for a single role permission."""

    module_name: str
    has_access: bool


class RoleWithPermissions(RolePublic):
    """Role schema including its module permissions."""

    permissions: list[RolePermissionPublic] = []


class RoleCreate(CamelModel):
    """Schema for creating a new role."""

    name: str = Field(max_length=100, min_length=1)
    description: str | None = Field(default=None, max_length=500)
    is_default: bool = False
    permissions: list[PermissionUpdate] = []


class RoleUpdate(CamelModel):
    """Schema for updating role name/description (not permissions)."""

    name: str | None = Field(default=None, max_length=100, min_length=1)
    description: str | None = Field(default=None, max_length=500)
