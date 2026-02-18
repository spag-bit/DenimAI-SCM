import uuid
from datetime import datetime
from typing import Literal

from sqlmodel import Field

from app.models.base import CamelModel


FactoryStatus = Literal["ACTIVE", "MAINTENANCE", "INACTIVE"]


class FactoryCreate(CamelModel):
    name: str = Field(min_length=1, max_length=200)
    status: FactoryStatus = "ACTIVE"


class FactoryUpdate(CamelModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    status: FactoryStatus | None = None


class FactoryPublic(CamelModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    name: str
    status: str
    created_at: datetime
    updated_at: datetime


class FactoriesPublic(CamelModel):
    data: list[FactoryPublic]
    count: int


class FactoryAssignmentRequest(CamelModel):
    """Request body for assigning factories to a user (PATCH /users/{id}/factories)."""

    factory_ids: list[uuid.UUID]
