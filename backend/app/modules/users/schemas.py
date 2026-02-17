import uuid
from datetime import datetime

from pydantic import EmailStr
from sqlmodel import Field

from app.models.base import CamelModel


class UserCreate(CamelModel):
    email: EmailStr = Field(max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserRegister(CamelModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


class UserUpdate(CamelModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    is_superuser: bool | None = None
    full_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserUpdateMe(CamelModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(CamelModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UserPublic(CamelModel):
    id: uuid.UUID
    email: EmailStr
    is_active: bool
    is_superuser: bool
    full_name: str | None = None
    created_at: datetime | None = None
    tenant_id: uuid.UUID
    role_id: uuid.UUID | None = None
    role_name: str | None = None


class UsersPublic(CamelModel):
    data: list[UserPublic]
    count: int


class RoleAssignmentRequest(CamelModel):
    """Request body for assigning a role to a user (PATCH /users/{id}/role)."""

    role_id: uuid.UUID
