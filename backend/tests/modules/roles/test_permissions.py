"""
Tests for RBAC permission enforcement.
"""
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.modules.roles.models import Role
from app.modules.roles.schemas import PermissionUpdate, RoleCreate
from app.modules.roles.service import assign_role_to_user, create_role, update_role_permissions
from app.modules.tenants.service import get_or_create_default_tenant
from tests.utils.user import authentication_token_from_email


@pytest.fixture
def qc_role_and_user(db: Session, client: TestClient):
    """Create a unique role with QC permission and a user assigned to it."""
    from app.modules.users.schemas import UserCreate
    from app.modules.users.service import create_user

    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    role_create = RoleCreate(
        name=f"QC Role {unique}",
        description="Test QC role",
        is_default=False,
        permissions=[
            PermissionUpdate(module_name="quality_control", has_access=True),
            PermissionUpdate(module_name="dashboard", has_access=True),
            PermissionUpdate(module_name="color_lab", has_access=False),
        ],
    )
    role = create_role(session=db, role_create=role_create, tenant_id=tenant.id)

    email = f"qc_user_{unique}@example.com"
    user = create_user(
        session=db,
        user_create=UserCreate(email=email, password="Test1234!", is_active=True, is_superuser=False),
        tenant_id=tenant.id,
    )
    assign_role_to_user(session=db, user_id=user.id, role_id=role.id)
    db.refresh(user)

    headers = authentication_token_from_email(client=client, email=email, db=db)
    return user, role, headers


def test_superuser_bypasses_permission_check(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    """AC 7: Superuser bypasses all permission checks."""
    response = client.get("/api/v1/users/me", headers=superuser_token_headers)
    assert response.status_code == 200


def test_user_with_permission_can_access_endpoint(
    client: TestClient, db: Session, qc_role_and_user
) -> None:
    """AC 1: User with QC permission has the right modules in /me/permissions."""
    _user, _role, headers = qc_role_and_user

    response = client.get("/api/v1/users/me/permissions", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "quality_control" in data["permissions"]
    assert "dashboard" in data["permissions"]
    assert "color_lab" not in data["permissions"]


def test_user_without_role_has_no_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str]
) -> None:
    """Users without a role should have an empty permissions list."""
    response = client.get("/api/v1/users/me/permissions", headers=normal_user_token_headers)
    assert response.status_code == 200
    assert response.json()["permissions"] == []


def test_permission_change_takes_effect_immediately(
    client: TestClient, db: Session, qc_role_and_user
) -> None:
    """AC 2: Permission changes take effect immediately without token refresh."""
    _user, role, headers = qc_role_and_user

    # color_lab is False initially
    response = client.get("/api/v1/users/me/permissions", headers=headers)
    assert "color_lab" not in response.json()["permissions"]

    # Grant color_lab access
    update_role_permissions(
        session=db,
        role_id=role.id,
        permissions=[PermissionUpdate(module_name="color_lab", has_access=True)],
    )

    # Same token, new request — should see the change immediately
    response = client.get("/api/v1/users/me/permissions", headers=headers)
    assert "color_lab" in response.json()["permissions"]


def test_user_without_permission_gets_403(
    db: Session, qc_role_and_user
) -> None:
    """AC 3: require_permission() raises 403 for a module the user lacks access to."""
    from app.api.deps import require_permission
    from app.core.exceptions import AppHTTPException

    user, _role, _headers = qc_role_and_user
    checker = require_permission("color_lab")  # QC user has no color_lab access
    with pytest.raises(AppHTTPException) as exc_info:
        checker(session=db, current_user=user)
    assert exc_info.value.status_code == 403


def test_403_response_has_permission_denied_code(
    db: Session, qc_role_and_user
) -> None:
    """AC 3: 403 from require_permission() must carry PERMISSION_DENIED code."""
    from app.api.deps import require_permission
    from app.core.exceptions import AppHTTPException

    user, _role, _headers = qc_role_and_user
    checker = require_permission("color_lab")
    with pytest.raises(AppHTTPException) as exc_info:
        checker(session=db, current_user=user)
    assert exc_info.value.code == "PERMISSION_DENIED"
    assert exc_info.value.detail == "Insufficient permissions"


def test_superuser_bypasses_rbac_dependency(db: Session) -> None:
    """AC 7: Superuser bypasses require_permission() at the dependency level."""
    from sqlmodel import select

    from app.api.deps import require_permission
    from app.core.config import settings
    from app.modules.users.models import User

    superuser = db.exec(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    ).first()
    assert superuser is not None and superuser.is_superuser

    checker = require_permission("color_lab")
    result = checker(session=db, current_user=superuser)
    assert result is None  # No exception raised


def test_cross_tenant_role_assignment_prevented(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 6: Role assignment must be tenant-scoped (service-layer validation)."""
    from app.core.exceptions import AppHTTPException
    from app.modules.users.schemas import UserCreate
    from app.modules.users.service import create_user

    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    # Create a role in the default tenant
    role_create = RoleCreate(
        name=f"Cross Tenant Role {unique}",
        description="Role for cross-tenant test",
        is_default=False,
        permissions=[],
    )
    role = create_role(session=db, role_create=role_create, tenant_id=tenant.id)

    # Create a second tenant
    from app.modules.tenants.models import Tenant
    other_tenant = Tenant(
        name=f"Other Tenant {unique}",
        slug=f"other-tenant-{unique}",
        is_active=True,
    )
    db.add(other_tenant)
    db.commit()
    db.refresh(other_tenant)

    # Create user in the OTHER tenant
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"cross_{unique}@example.com",
            password="Test1234!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=other_tenant.id,
    )

    # Assigning default-tenant role to other-tenant user should fail
    with pytest.raises(AppHTTPException) as exc_info:
        assign_role_to_user(session=db, user_id=user.id, role_id=role.id)

    assert exc_info.value.status_code == 400
    assert exc_info.value.code == "CROSS_TENANT_ROLE_ASSIGNMENT"
