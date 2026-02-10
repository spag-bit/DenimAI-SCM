import json
import logging
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlmodel import Field, Session, SQLModel

from app.models.base import get_datetime_utc

logger = logging.getLogger("audit")


class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_log"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    tenant_id: uuid.UUID | None = Field(default=None, sa_column=Column(UUID(as_uuid=True), nullable=True))
    user_id: uuid.UUID | None = Field(default=None, sa_column=Column(UUID(as_uuid=True), nullable=True))
    action: str = Field(sa_column=Column(String(100), nullable=False))
    resource_type: str | None = Field(default=None, sa_column=Column(String(50), nullable=True))
    resource_id: uuid.UUID | None = Field(default=None, sa_column=Column(UUID(as_uuid=True), nullable=True))
    details: dict | None = Field(default=None, sa_column=Column(JSONB, nullable=True))
    ip_address: str | None = Field(default=None, sa_column=Column(String(45), nullable=True))
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )

    __table_args__ = (
        Index("ix_audit_log_tenant_id", "tenant_id"),
        Index("ix_audit_log_user_id", "user_id"),
        Index("ix_audit_log_action", "action"),
        Index("ix_audit_log_created_at", "created_at"),
    )


class AuditService:
    """Dual logging audit service: writes to DB table AND structured JSON to stdout."""

    @staticmethod
    def log(
        session: Session,
        *,
        action: str,
        user_id: uuid.UUID | None = None,
        tenant_id: uuid.UUID | None = None,
        resource_type: str | None = None,
        resource_id: uuid.UUID | None = None,
        details: dict | None = None,
        ip_address: str | None = None,
    ) -> AuditLog:
        """Record an audit log entry to both DB and structured stdout."""
        entry = AuditLog(
            action=action,
            user_id=user_id,
            tenant_id=tenant_id,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=ip_address,
        )

        # Write to database
        session.add(entry)
        session.commit()
        session.refresh(entry)

        # Write structured JSON to stdout
        log_data = {
            "event": "audit",
            "id": str(entry.id),
            "action": action,
            "user_id": str(user_id) if user_id else None,
            "tenant_id": str(tenant_id) if tenant_id else None,
            "resource_type": resource_type,
            "resource_id": str(resource_id) if resource_id else None,
            "details": details,
            "ip_address": ip_address,
            "created_at": entry.created_at.isoformat() if entry.created_at else None,
        }
        logger.info(json.dumps(log_data))

        return entry
