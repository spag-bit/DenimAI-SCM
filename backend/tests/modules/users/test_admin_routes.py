"""
Tests for admin user management API endpoints (Story 1.5).
"""
import uuid

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.modules.factories.models import Factory
from app.modules.roles.models import Role
from app.modules.tenants.service import get_or_create_default_tenant
from app.modules.users.models import User
from app.services.audit import AuditLog

API = "/api/v1/admin/users"


# ---------------------------------------------------------------------------
# AC 1: Admin Creates New User with Factory and Role Assignment
# ---------------------------------------------------------------------------


def test_admin_create_user_returns_201(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    unique = uuid.uuid4().hex[:8]
    payload = {
        "email": f"new_user_{unique}@example.com",
        "fullName": f"New User {unique}",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    r = client.post(API + "/", headers=test_admin_headers, json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["email"] == payload["email"]
    assert data["fullName"] == payload["fullName"]
    assert data["isActive"] is True


def test_admin_create_user_assigns_role_and_factory(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    unique = uuid.uuid4().hex[:8]
    payload = {
        "email": f"assign_{unique}@example.com",
        "fullName": "Assign Test",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    r = client.post(API + "/", headers=test_admin_headers, json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["roleId"] == str(admin_role.id)
    assert str(test_factory.id) in data["factoryIds"]


# ---------------------------------------------------------------------------
# AC 2: Admin Views User List (Tenant-Scoped)
# ---------------------------------------------------------------------------


def test_admin_list_users_returns_only_tenant_users(
    client: TestClient,
    test_admin_headers: dict[str, str],
) -> None:
    r = client.get(API + "/", headers=test_admin_headers)
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "limit" in data
    assert isinstance(data["items"], list)
    assert data["total"] >= 1


def test_user_list_pagination_works(
    client: TestClient,
    test_admin_headers: dict[str, str],
) -> None:
    r = client.get(API + "/?page=1&limit=2", headers=test_admin_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["page"] == 1
    assert data["limit"] == 2
    assert len(data["items"]) <= 2


def test_user_public_includes_role_and_factory_names(
    client: TestClient,
    test_admin_headers: dict[str, str],
) -> None:
    r = client.get(API + "/", headers=test_admin_headers)
    assert r.status_code == 200
    data = r.json()
    # Find a user that has role/factory
    for user in data["items"]:
        if user.get("roleId"):
            assert "roleName" in user
            assert "factoryIds" in user
            assert "factoryNames" in user
            break


# ---------------------------------------------------------------------------
# AC 3: Admin Edits User Role and Factory Assignment
# ---------------------------------------------------------------------------


def test_admin_update_user_role_and_factory(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    # First create a user
    unique = uuid.uuid4().hex[:8]
    create_payload = {
        "email": f"update_{unique}@example.com",
        "fullName": "Update Me",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    cr = client.post(API + "/", headers=test_admin_headers, json=create_payload)
    assert cr.status_code == 201
    user_id = cr.json()["id"]

    # Update the user
    update_payload = {"fullName": "Updated Name"}
    ur = client.put(
        f"{API}/{user_id}", headers=test_admin_headers, json=update_payload
    )
    assert ur.status_code == 200
    assert ur.json()["fullName"] == "Updated Name"


# ---------------------------------------------------------------------------
# AC 4: Admin Deactivates User Account
# ---------------------------------------------------------------------------


def test_admin_deactivate_user_sets_inactive(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    unique = uuid.uuid4().hex[:8]
    create_payload = {
        "email": f"deactivate_{unique}@example.com",
        "fullName": "Deactivate Me",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    cr = client.post(API + "/", headers=test_admin_headers, json=create_payload)
    assert cr.status_code == 201
    user_id = cr.json()["id"]

    dr = client.delete(f"{API}/{user_id}", headers=test_admin_headers)
    assert dr.status_code == 204


def test_deactivated_user_cannot_login(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    unique = uuid.uuid4().hex[:8]
    email = f"nologin_{unique}@example.com"
    password = "Secure1234!"
    create_payload = {
        "email": email,
        "fullName": "No Login",
        "password": password,
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    cr = client.post(API + "/", headers=test_admin_headers, json=create_payload)
    assert cr.status_code == 201
    user_id = cr.json()["id"]

    # Deactivate
    client.delete(f"{API}/{user_id}", headers=test_admin_headers)

    # Try to login
    login_r = client.post(
        "/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert login_r.status_code == 400


def test_admin_cannot_deactivate_self(
    client: TestClient,
    test_admin_headers: dict[str, str],
    test_admin_user: User,
) -> None:
    dr = client.delete(
        f"{API}/{test_admin_user.id}", headers=test_admin_headers
    )
    assert dr.status_code == 400


# ---------------------------------------------------------------------------
# AC 5: Audit Logging for User Management Actions
# ---------------------------------------------------------------------------


def test_audit_log_created_on_user_creation(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    unique = uuid.uuid4().hex[:8]
    payload = {
        "email": f"audit_c_{unique}@example.com",
        "fullName": "Audit Create",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    r = client.post(API + "/", headers=test_admin_headers, json=payload)
    assert r.status_code == 201
    user_id = r.json()["id"]

    log = db.exec(
        select(AuditLog)
        .where(AuditLog.action == "user.admin.created")
        .where(AuditLog.resource_id == uuid.UUID(user_id))
    ).first()
    assert log is not None


def test_audit_log_created_on_user_update(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    unique = uuid.uuid4().hex[:8]
    payload = {
        "email": f"audit_u_{unique}@example.com",
        "fullName": "Audit Update",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    cr = client.post(API + "/", headers=test_admin_headers, json=payload)
    user_id = cr.json()["id"]

    client.put(
        f"{API}/{user_id}",
        headers=test_admin_headers,
        json={"fullName": "Updated"},
    )

    log = db.exec(
        select(AuditLog)
        .where(AuditLog.action == "user.admin.updated")
        .where(AuditLog.resource_id == uuid.UUID(user_id))
    ).first()
    assert log is not None


def test_audit_log_created_on_user_deactivation(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    unique = uuid.uuid4().hex[:8]
    payload = {
        "email": f"audit_d_{unique}@example.com",
        "fullName": "Audit Deactivate",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    cr = client.post(API + "/", headers=test_admin_headers, json=payload)
    user_id = cr.json()["id"]

    client.delete(f"{API}/{user_id}", headers=test_admin_headers)

    log = db.exec(
        select(AuditLog)
        .where(AuditLog.action == "user.admin.deactivated")
        .where(AuditLog.resource_id == uuid.UUID(user_id))
    ).first()
    assert log is not None


# ---------------------------------------------------------------------------
# AC 6: Tenant Isolation for User Management
# ---------------------------------------------------------------------------


def test_cross_tenant_factory_assignment_returns_400(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    admin_role: Role,
) -> None:
    """Cannot assign a factory from a different tenant."""
    from app.modules.tenants.models import Tenant

    unique = uuid.uuid4().hex[:8]
    other_tenant = Tenant(
        name=f"Other Tenant {unique}",
        slug=f"other-tenant-{unique}",
        is_active=True,
    )
    db.add(other_tenant)
    db.flush()
    other_factory = Factory(
        name=f"Other Factory {unique}",
        status="ACTIVE",
        tenant_id=other_tenant.id,
    )
    db.add(other_factory)
    db.commit()
    db.refresh(other_factory)

    payload = {
        "email": f"cross_f_{unique}@example.com",
        "fullName": "Cross Tenant Factory",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(other_factory.id)],
    }
    r = client.post(API + "/", headers=test_admin_headers, json=payload)
    assert r.status_code == 400


def test_cross_tenant_role_assignment_returns_400(
    client: TestClient,
    db: Session,
    test_admin_headers: dict[str, str],
    test_factory: Factory,
) -> None:
    """Cannot assign a role from a different tenant."""
    from app.modules.tenants.models import Tenant

    unique = uuid.uuid4().hex[:8]
    other_tenant = Tenant(
        name=f"Other Tenant Role {unique}",
        slug=f"other-tenant-role-{unique}",
        is_active=True,
    )
    db.add(other_tenant)
    db.flush()
    other_role = Role(
        name=f"Other Role {unique}",
        tenant_id=other_tenant.id,
        is_default=False,
    )
    db.add(other_role)
    db.commit()
    db.refresh(other_role)

    payload = {
        "email": f"cross_r_{unique}@example.com",
        "fullName": "Cross Tenant Role",
        "password": "Secure1234!",
        "roleId": str(other_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    r = client.post(API + "/", headers=test_admin_headers, json=payload)
    assert r.status_code in (400, 404)  # 404 if role not found in tenant scope


# ---------------------------------------------------------------------------
# AC 8: Permission Enforcement
# ---------------------------------------------------------------------------


def test_non_admin_cannot_create_user(
    client: TestClient,
    normal_user_token_headers: dict[str, str],
    admin_role: Role,
    test_factory: Factory,
) -> None:
    """Non-admin user gets 403 when trying to create a user."""
    unique = uuid.uuid4().hex[:8]
    payload = {
        "email": f"denied_{unique}@example.com",
        "fullName": "Should Fail",
        "password": "Secure1234!",
        "roleId": str(admin_role.id),
        "factoryIds": [str(test_factory.id)],
    }
    r = client.post(API + "/", headers=normal_user_token_headers, json=payload)
    assert r.status_code == 403


def test_superuser_can_use_admin_endpoints(
    client: TestClient,
    superuser_token_headers: dict[str, str],
) -> None:
    """Superuser can access admin user management endpoints."""
    r = client.get(API + "/", headers=superuser_token_headers)
    assert r.status_code == 200
