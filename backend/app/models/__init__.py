# Re-export all models from their modular locations for backward compatibility.
# New code should import directly from the module (e.g., app.modules.users.models).

import uuid
from datetime import datetime

from sqlalchemy import DateTime
from sqlmodel import Field, Relationship, SQLModel

from app.models.base import (
    CamelModel,
    Message,
    get_datetime_utc,
    UUIDMixin,
    TimestampMixin,
    TenantMixin,
    BaseModel,
    TenantModel,
)
from app.modules.tenants.models import Tenant
from app.modules.tenants.schemas import TenantCreate, TenantPublic
from app.modules.auth.schemas import NewPassword, Token, TokenPayload
# Factories must be imported BEFORE users to avoid circular imports:
# users/models.py imports UserFactory from factories/association.py at runtime.
# Loading factories/models.py first ensures app.models is already in sys.modules
# when factories/models.py imports from app.models.base, so __init__.py is not re-run.
from app.modules.factories.association import UserFactory
from app.modules.factories.models import Factory
from app.modules.factories.schemas import (
    FactoryCreate,
    FactoryPublic,
    FactoryUpdate,
    FactoriesPublic,
)
from app.modules.users.models import User, UserBase
from app.modules.users.schemas import (
    UpdatePassword,
    UserCreate,
    UserPublic,
    UserRegister,
    UsersPublic,
    UserUpdate,
    UserUpdateMe,
)
from app.modules.roles.models import Role, RolePermission
from app.modules.roles.schemas import (
    RoleCreate,
    RolePublic,
    RoleUpdate,
    RoleWithPermissions,
    PermissionUpdate,
)

__all__ = [
    "SQLModel",
    "get_datetime_utc",
    "CamelModel",
    "UUIDMixin",
    "TimestampMixin",
    "TenantMixin",
    "BaseModel",
    "TenantModel",
    "Tenant",
    "TenantCreate",
    "TenantPublic",
    "UserBase",
    "UserCreate",
    "UserRegister",
    "UserUpdate",
    "UserUpdateMe",
    "UpdatePassword",
    "User",
    "UserPublic",
    "UsersPublic",
    "Role",
    "RolePermission",
    "RoleCreate",
    "RolePublic",
    "RoleUpdate",
    "RoleWithPermissions",
    "PermissionUpdate",
    "Factory",
    "UserFactory",
    "FactoryCreate",
    "FactoryPublic",
    "FactoryUpdate",
    "FactoriesPublic",
    "ItemBase",
    "ItemCreate",
    "ItemUpdate",
    "Item",
    "ItemPublic",
    "ItemsPublic",
    "Message",
    "Token",
    "TokenPayload",
    "NewPassword",
]


# Item models remain here (will move to modules/items/ in a future story)
class ItemBase(CamelModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


class ItemCreate(ItemBase):
    pass


class ItemUpdate(ItemBase):
    title: str | None = Field(default=None, min_length=1, max_length=255)  # type: ignore


class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="items")

    # Multi-tenancy: Item belongs to a tenant
    tenant_id: uuid.UUID = Field(
        foreign_key="tenant.id",
        index=True,
        nullable=False,
    )


class ItemPublic(ItemBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime | None = None


class ItemsPublic(CamelModel):
    data: list[ItemPublic]
    count: int
