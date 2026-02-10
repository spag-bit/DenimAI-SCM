import uuid

from app.models.base import CamelModel


class TenantCreate(CamelModel):
    """Schema for creating a new tenant."""

    name: str
    slug: str
    is_active: bool = True


class TenantPublic(CamelModel):
    """Schema for tenant data returned to clients."""

    id: uuid.UUID
    name: str
    slug: str
    is_active: bool
