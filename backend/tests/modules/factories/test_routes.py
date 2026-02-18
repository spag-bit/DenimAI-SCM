"""
Tests for factory CRUD API endpoints (AC 3, 5, 6).
"""
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.modules.factories.models import Factory
from app.modules.factories.service import create_factory
from app.modules.factories.schemas import FactoryCreate
from app.modules.tenants.service import get_or_create_default_tenant


def test_create_factory_returns_201(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 6: Admin can create a new factory."""
    unique = uuid.uuid4().hex[:8]
    factory_data = {
        "name": f"Test Factory {unique}",
        "status": "ACTIVE",
    }

    response = client.post(
        "/api/v1/factories", headers=superuser_token_headers, json=factory_data
    )
    assert response.status_code == 201
    data = response.json()

    assert data["name"] == factory_data["name"]
    assert data["status"] == "ACTIVE"
    assert "id" in data
    assert "tenantId" in data


def test_list_factories_returns_only_tenant_factories(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 3: Admin can list all factories for their tenant."""
    response = client.get("/api/v1/factories", headers=superuser_token_headers)
    assert response.status_code == 200
    data = response.json()

    assert "data" in data
    assert "count" in data
    assert isinstance(data["data"], list)
    # At least the default "Main Factory" should exist
    factory_names = [f["name"] for f in data["data"]]
    assert "Main Factory" in factory_names


def test_update_factory_status(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 6: Admin can update factory status."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    # Create a factory to update
    factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Update Test {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )

    update_data = {"status": "MAINTENANCE"}
    response = client.put(
        f"/api/v1/factories/{factory.id}",
        headers=superuser_token_headers,
        json=update_data,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "MAINTENANCE"


def test_delete_factory_with_assigned_users_returns_400(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 6: Cannot delete a factory that has users assigned."""
    # We use the "Main Factory" which has the superuser assigned
    response = client.get("/api/v1/factories", headers=superuser_token_headers)
    assert response.status_code == 200
    factories = response.json()["data"]
    main_factory = next((f for f in factories if f["name"] == "Main Factory"), None)
    assert main_factory is not None

    response = client.delete(
        f"/api/v1/factories/{main_factory['id']}",
        headers=superuser_token_headers,
    )
    # Should be 400 because superuser is assigned to Main Factory
    assert response.status_code == 400
    data = response.json()
    assert data["code"] == "FACTORY_HAS_USERS"


def test_non_admin_cannot_create_factory(
    client: TestClient,
    db: Session,
    normal_user_token_headers: dict[str, str],
) -> None:
    """AC 6: Non-admin cannot create a factory."""
    factory_data = {"name": "Unauthorized Factory", "status": "ACTIVE"}
    response = client.post(
        "/api/v1/factories",
        headers=normal_user_token_headers,
        json=factory_data,
    )
    assert response.status_code == 403


def test_create_factory_duplicate_name_returns_400(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 6: Cannot create two factories with the same name in one tenant."""
    unique = uuid.uuid4().hex[:8]
    factory_data = {"name": f"Duplicate Test {unique}", "status": "ACTIVE"}

    # Create first factory
    response = client.post(
        "/api/v1/factories", headers=superuser_token_headers, json=factory_data
    )
    assert response.status_code == 201

    # Attempt duplicate
    response = client.post(
        "/api/v1/factories", headers=superuser_token_headers, json=factory_data
    )
    assert response.status_code == 400
    assert response.json()["code"] == "FACTORY_NAME_EXISTS"


def test_delete_empty_factory_returns_204(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 6: Can delete a factory with no assigned users."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Empty Factory {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )

    response = client.delete(
        f"/api/v1/factories/{factory.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 204


def test_cross_tenant_factory_access_denied(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """AC 5: Cannot access factories from another tenant via API."""
    from app.modules.tenants.models import Tenant as TenantModel

    unique = uuid.uuid4().hex[:8]

    # Create a second tenant with its own factory
    other_tenant = TenantModel(
        name=f"Other Tenant {unique}",
        slug=f"other-tenant-{unique}",
        is_active=True,
    )
    db.add(other_tenant)
    db.commit()
    db.refresh(other_tenant)

    other_factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Other Factory {unique}", status="ACTIVE"),
        tenant_id=other_tenant.id,
    )

    # Attempt to update a factory from a different tenant — should return 404
    response = client.put(
        f"/api/v1/factories/{other_factory.id}",
        headers=superuser_token_headers,
        json={"name": "Hijacked Factory"},
    )
    assert response.status_code == 404

    # Attempt to delete a factory from a different tenant — should return 404
    response = client.delete(
        f"/api/v1/factories/{other_factory.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404


def test_update_factory_duplicate_name_returns_400(
    client: TestClient, db: Session, superuser_token_headers: dict[str, str]
) -> None:
    """H3 fix: Cannot rename a factory to a name that already exists in the tenant."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory_a = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Rename A {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    factory_b = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Rename B {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )

    # Try to rename factory_b to factory_a's name
    response = client.put(
        f"/api/v1/factories/{factory_b.id}",
        headers=superuser_token_headers,
        json={"name": f"Rename A {unique}"},
    )
    assert response.status_code == 400
    assert response.json()["code"] == "FACTORY_NAME_EXISTS"
