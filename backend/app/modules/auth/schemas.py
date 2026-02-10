from sqlmodel import Field, SQLModel

from app.models.base import CamelModel


class Token(SQLModel):
    """OAuth2 token response — uses snake_case per RFC 6749."""

    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"


class TokenPayload(SQLModel):
    """JWT payload — internal, not subject to API casing conventions."""

    sub: str | None = None
    type: str | None = None
    tenant_id: str | None = None


class NewPassword(CamelModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)
