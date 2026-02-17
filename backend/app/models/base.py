import uuid as uuid_module
import warnings
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from pydantic import ConfigDict
from pydantic.alias_generators import to_camel
from sqlalchemy import DateTime
from sqlmodel import Field, SQLModel

if TYPE_CHECKING:
    pass  # For future type hints if needed

# Suppress Pydantic warnings about alias_generator + SQLModel Field() interaction.
# These are cosmetic: the camelCase aliases work correctly for JSON serialization,
# but Pydantic warns because SQLModel passes alias attrs via Field() internally.
warnings.filterwarnings(
    "ignore",
    message=".*alias.*was provided to the `Field\\(\\)` function.*",
    category=UserWarning,
)


def get_datetime_utc() -> datetime:
    return datetime.now(timezone.utc)


# =============================================================================
# Mixins (table=False) - Composable building blocks for models
# =============================================================================


class UUIDMixin(SQLModel):
    """Provides UUID primary key field. Use as mixin for table models."""

    id: uuid_module.UUID = Field(default_factory=uuid_module.uuid4, primary_key=True)


class TimestampMixin(SQLModel):
    """Provides created_at and updated_at timestamp fields."""

    created_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    updated_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
        sa_column_kwargs={"onupdate": get_datetime_utc},
    )


class TenantMixin(SQLModel):
    """Provides tenant_id field for multi-tenant isolation."""

    tenant_id: uuid_module.UUID = Field(
        foreign_key="tenant.id",
        index=True,
        nullable=False,
    )


# =============================================================================
# Base Models (table=False) - Complete base classes for domain models
# =============================================================================


class BaseModel(UUIDMixin, TimestampMixin, SQLModel):
    """
    Base model for non-tenant-scoped entities (e.g., Tenant itself).
    Provides: id (UUID), created_at, updated_at.
    Subclass with table=True to create a table model.
    """

    pass


class TenantModel(UUIDMixin, TimestampMixin, TenantMixin, SQLModel):
    """
    Base model for tenant-scoped entities.
    Provides: id (UUID), tenant_id (FK), created_at, updated_at.
    All domain models that require tenant isolation should inherit from this.
    Subclass with table=True to create a table model.
    """

    pass


# =============================================================================
# Schema Base Classes
# =============================================================================


class CamelModel(SQLModel):
    """Base schema class with camelCase JSON serialization."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class Message(CamelModel):
    message: str
