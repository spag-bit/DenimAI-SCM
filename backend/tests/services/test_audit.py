import json
import logging
import uuid

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.core.config import settings
from app.services.audit import AuditLog, AuditService
from tests.utils.utils import random_email, random_lower_string


def test_audit_log_creates_db_entry(db: Session) -> None:
    """Verify audit log writes to database."""
    user_id = uuid.uuid4()
    entry = AuditService.log(
        db,
        action="test.action",
        user_id=user_id,
        resource_type="test",
        details={"key": "value"},
        ip_address="127.0.0.1",
    )
    assert entry.id is not None
    assert entry.action == "test.action"
    assert entry.user_id == user_id
    assert entry.ip_address == "127.0.0.1"
    assert entry.details == {"key": "value"}


def test_audit_log_writes_structured_json_to_stdout(
    db: Session, caplog: logging.LogRecord
) -> None:
    """Verify audit log outputs structured JSON to stdout."""
    with caplog.at_level(logging.INFO, logger="audit"):
        AuditService.log(
            db,
            action="test.stdout",
            resource_type="test",
            details={"test": True},
        )

    # Check that structured JSON was logged
    assert len(caplog.records) > 0
    log_record = caplog.records[-1]
    log_data = json.loads(log_record.message)
    assert log_data["event"] == "audit"
    assert log_data["action"] == "test.stdout"
    assert log_data["details"] == {"test": True}


def test_audit_log_on_login_success(client: TestClient, db: Session) -> None:
    """Verify audit log entry is created on successful login."""
    login_data = {
        "username": settings.FIRST_SUPERUSER,
        "password": settings.FIRST_SUPERUSER_PASSWORD,
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    assert r.status_code == 200

    # Check audit log entry exists
    statement = select(AuditLog).where(
        AuditLog.action == "user.login.success",
    ).order_by(AuditLog.created_at.desc())  # type: ignore
    entry = db.exec(statement).first()
    assert entry is not None
    assert entry.resource_type == "user"


def test_audit_log_on_login_failure(client: TestClient, db: Session) -> None:
    """Verify audit log entry is created on failed login."""
    email = random_email()
    login_data = {
        "username": email,
        "password": "wrong_password_A1",
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    assert r.status_code == 400

    # Check audit log entry exists
    statement = select(AuditLog).where(
        AuditLog.action == "user.login.failed",
    ).order_by(AuditLog.created_at.desc())  # type: ignore
    entry = db.exec(statement).first()
    assert entry is not None
    assert entry.details is not None
    assert entry.details.get("reason") == "invalid_credentials"


def test_audit_log_on_registration(client: TestClient, db: Session) -> None:
    """Verify audit log entry is created on registration."""
    email = random_email()
    password = random_lower_string() + "A1"
    data = {"email": email, "password": password, "full_name": "Audit Test"}
    r = client.post(f"{settings.API_V1_STR}/users/signup", json=data)
    assert r.status_code == 200

    # Check audit log entry exists
    statement = select(AuditLog).where(
        AuditLog.action == "user.register.success",
    ).order_by(AuditLog.created_at.desc())  # type: ignore
    entry = db.exec(statement).first()
    assert entry is not None
    assert entry.details is not None
    assert entry.details.get("email") == email
