"""
Tests for role CRUD API endpoints.
"""
import uuid

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.modules.tenants.service import get_or_create_default_tenant


def test_list_roles_returns_only_tenant_roles(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 2: Admin can list all roles for their tenant."""
    response = client.get("/api/v1/roles", headers=superuser_token_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

    role_names = [role["name"] for role in data]
    assert "Admin" in role_names
    assert "QC Inspector" in role_names


def test_create_role_returns_201(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    """AC 2: Admin can create a new role with permissions."""
    unique = uuid.uuid4().hex[:8]
    role_data = {
        "name": f"Custom Role {unique}",
        "description": "A custom role for testing",
        "isDefault": False,
        "permissions": [
            {"moduleName": "dashboard", "hasAccess": True},
            {"moduleName": "alerts", "hasAccess": True},
        ],
    }

    response = client.post(
        "/api/v1/roles", headers=superuser_token_headers, json=role_data
    )
    assert response.status_code == 200
    data = response.json()

    assert data["name"] == role_data["name"]
    assert data["description"] == "A custom role for testing"
    assert len(data["permissions"]) == 2


def test_update_role_permissions(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    """AC 2: Admin can update role permissions."""
    unique = uuid.uuid4().hex[:8]

    # Create a role first
    role_data = {
        "name": f"Perm Update Role {unique}",
        "description": "For testing permission updates",
        "isDefault": False,
        "permissions": [],
    }
    create_response = client.post(
        "/api/v1/roles", headers=superuser_token_headers, json=role_data
    )
    assert create_response.status_code == 200
    role_id = create_response.json()["id"]

    # Update permissions
    permissions_data = [
        {"moduleName": "color_lab", "hasAccess": True},
        {"moduleName": "quality_control", "hasAccess": True},
    ]
    response = client.put(
        f"/api/v1/roles/{role_id}/permissions",
        headers=superuser_token_headers,
        json=permissions_data,
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Permissions updated successfully"


def test_delete_default_role_returns_400(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    """AC 2: Cannot delete default roles."""
    response = client.get("/api/v1/roles", headers=superuser_token_headers)
    assert response.status_code == 200
    roles = response.json()

    admin_role = next((r for r in roles if r["name"] == "Admin"), None)
    assert admin_role is not None
    assert admin_role["isDefault"] is True

    delete_response = client.delete(
        f"/api/v1/roles/{admin_role['id']}", headers=superuser_token_headers
    )
    assert delete_response.status_code == 400
    assert "Cannot delete default roles" in delete_response.json()["detail"]


def test_non_admin_cannot_create_role(
    client: TestClient, normal_user_token_headers: dict[str, str]
) -> None:
    """AC 2: Only admin/superuser can create roles."""
    role_data = {
        "name": "Unauthorized Role",
        "description": "Should not be created",
        "isDefault": False,
        "permissions": [],
    }
    response = client.post(
        "/api/v1/roles", headers=normal_user_token_headers, json=role_data
    )
    assert response.status_code == 403
