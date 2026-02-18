"""
UserFactory association table for User-Factory many-to-many relationship.

Defined in a standalone module to avoid circular imports.
(factories/models.py imports from app.models.base which triggers app/models/__init__.py,
which imports users/models.py. If users/models.py imported from factories/models.py,
it would create a circular dependency.)
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, UniqueConstraint
from sqlmodel import Field, SQLModel


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


class UserFactory(SQLModel, table=True):
    """
    Association table for User-Factory many-to-many relationship.
    A user can be assigned to multiple factories; a factory can have multiple users.
    """

    __tablename__ = "user_factory"
    __table_args__ = (
        UniqueConstraint("user_id", "factory_id", name="uq_user_factory"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(
        foreign_key="user.id",
        nullable=False,
        index=True,
        ondelete="CASCADE",
    )
    factory_id: uuid.UUID = Field(
        foreign_key="factory.id",
        nullable=False,
        index=True,
        ondelete="CASCADE",
    )
    assigned_at: datetime = Field(
        default_factory=_now_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
