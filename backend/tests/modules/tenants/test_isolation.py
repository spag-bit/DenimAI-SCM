"""
Multi-Tenant Data Isolation Tests

Tests for Story 1.2: Verify tenant isolation, JWT tenant context,
and cross-tenant access prevention.
"""
import uuid
from datetime import timedelta

import jwt
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.core.config import settings
from app.core import security
from app.models import ItemCreate, UserCreate
from app.modules.tenants.models import Tenant
from app.modules.tenants.service import (
    DEFAULT_TENANT_ID,
    create_tenant,
    get_or_create_default_tenant,
)
from app.modules.tenants.schemas import TenantCreate
from app.modules.users.service import create_user
from app import crud
from tests.utils.user import user_authentication_headers


def _create_tenant_b(db: Session) -> Tenant:
    """Helper to create a second tenant for isolation tests."""
    return create_tenant(
        session=db,
        tenant_create=TenantCreate(
            name="Tenant B",
            slug=f"tenant-b-{uuid.uuid4().hex[:8]}",
        ),
    )


class TestTenantIsolation:
    """Test cross-tenant access prevention (AC 2)."""

    def test_user_cannot_access_other_tenant_user_returns_404(
        self, client: TestClient, db: Session
    ):
        """Non-superuser from tenant A cannot see tenant B user — returns 404."""
        tenant_b = _create_tenant_b(db)

        # Create user in tenant B
        user_b = create_user(
            session=db,
            user_create=UserCreate(
                email=f"user-b-{uuid.uuid4().hex[:8]}@example.com",
                password="password123",
            ),
            tenant_id=tenant_b.id,
        )

        # Create a non-superuser in default tenant and get their token
        email_a = f"user-a-{uuid.uuid4().hex[:8]}@example.com"
        password_a = "password123"
        create_user(
            session=db,
            user_create=UserCreate(email=email_a, password=password_a),
            tenant_id=DEFAULT_TENANT_ID,
        )
        headers = user_authentication_headers(
            client=client, email=email_a, password=password_a
        )

        # Attempt to access tenant B user — should get 404
        response = client.get(
            f"{settings.API_V1_STR}/users/{user_b.id}", headers=headers
        )
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"

    def test_user_cannot_see_other_tenant_items_returns_404(
        self, client: TestClient, db: Session
    ):
        """Non-superuser from tenant A cannot see tenant B item — returns 404."""
        tenant_b = _create_tenant_b(db)

        # Create user and item in tenant B
        user_b = create_user(
            session=db,
            user_create=UserCreate(
                email=f"item-owner-b-{uuid.uuid4().hex[:8]}@example.com",
                password="password123",
            ),
            tenant_id=tenant_b.id,
        )
        item_b = crud.create_item(
            session=db,
            item_in=ItemCreate(title="Tenant B Item", description="Secret"),
            owner_id=user_b.id,
            tenant_id=tenant_b.id,
        )

        # Create a non-superuser in default tenant and get their token
        email_a = f"item-viewer-a-{uuid.uuid4().hex[:8]}@example.com"
        password_a = "password123"
        create_user(
            session=db,
            user_create=UserCreate(email=email_a, password=password_a),
            tenant_id=DEFAULT_TENANT_ID,
        )
        headers = user_authentication_headers(
            client=client, email=email_a, password=password_a
        )

        # Attempt to access tenant B item — should get 404
        response = client.get(
            f"{settings.API_V1_STR}/items/{item_b.id}", headers=headers
        )
        assert response.status_code == 404
        assert response.json()["detail"] == "Item not found"


class TestSuperuserCrossTenantAccess:
    """Test superuser cross-tenant access (AC 6)."""

    def test_superuser_can_access_cross_tenant_user(
        self, client: TestClient, db: Session
    ):
        """Superuser can see users from any tenant."""
        tenant_b = _create_tenant_b(db)

        user_b = create_user(
            session=db,
            user_create=UserCreate(
                email=f"su-cross-{uuid.uuid4().hex[:8]}@example.com",
                password="password123",
            ),
            tenant_id=tenant_b.id,
        )

        login_data = {
            "username": settings.FIRST_SUPERUSER,
            "password": settings.FIRST_SUPERUSER_PASSWORD,
        }
        r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

        response = client.get(
            f"{settings.API_V1_STR}/users/{user_b.id}", headers=headers
        )
        assert response.status_code == 200
        assert response.json()["id"] == str(user_b.id)

    def test_superuser_can_access_cross_tenant_item(
        self, client: TestClient, db: Session
    ):
        """Superuser can see items from any tenant."""
        tenant_b = _create_tenant_b(db)
        user_b = create_user(
            session=db,
            user_create=UserCreate(
                email=f"su-item-cross-{uuid.uuid4().hex[:8]}@example.com",
                password="password123",
            ),
            tenant_id=tenant_b.id,
        )
        item_b = crud.create_item(
            session=db,
            item_in=ItemCreate(title="Cross-tenant item", description="Visible to SU"),
            owner_id=user_b.id,
            tenant_id=tenant_b.id,
        )

        login_data = {
            "username": settings.FIRST_SUPERUSER,
            "password": settings.FIRST_SUPERUSER_PASSWORD,
        }
        r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

        response = client.get(
            f"{settings.API_V1_STR}/items/{item_b.id}", headers=headers
        )
        assert response.status_code == 200
        assert response.json()["id"] == str(item_b.id)


class TestJWTTenantContext:
    """Test JWT contains tenant_id claim (AC 1)."""

    def test_jwt_contains_tenant_id_claim(self, client: TestClient, db: Session):
        """Verify login returns JWT with tenant_id claim."""
        login_data = {
            "username": settings.FIRST_SUPERUSER,
            "password": settings.FIRST_SUPERUSER_PASSWORD,
        }
        r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
        tokens = r.json()

        payload = jwt.decode(
            tokens["access_token"],
            settings.SECRET_KEY,
            algorithms=[security.ALGORITHM],
        )

        assert "tenant_id" in payload
        assert payload["tenant_id"] is not None
        uuid.UUID(payload["tenant_id"])

    def test_refresh_token_contains_tenant_id(self, client: TestClient, db: Session):
        """Verify refresh token also contains tenant_id."""
        login_data = {
            "username": settings.FIRST_SUPERUSER,
            "password": settings.FIRST_SUPERUSER_PASSWORD,
        }
        r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
        tokens = r.json()

        payload = jwt.decode(
            tokens["refresh_token"],
            settings.SECRET_KEY,
            algorithms=[security.ALGORITHM],
        )

        assert "tenant_id" in payload
        assert payload["tenant_id"] is not None

    def test_missing_tenant_id_in_token_returns_403(
        self, client: TestClient, db: Session
    ):
        """Token without tenant_id should be rejected with 403."""
        # Use a real user so get_current_user passes — the tenant check should fail
        from app.modules.users.service import create_user
        from app.models import UserCreate

        user = create_user(
            session=db,
            user_create=UserCreate(
                email=f"no-tenant-{uuid.uuid4().hex[:8]}@example.com",
                password="password123",
            ),
            tenant_id=DEFAULT_TENANT_ID,
        )

        # Create a token manually without tenant_id
        token = security.create_access_token(
            subject=str(user.id),
            expires_delta=timedelta(minutes=30),
            tenant_id=None,
        )
        headers = {"Authorization": f"Bearer {token}"}

        # Accessing an endpoint that requires CurrentTenantId should fail
        response = client.get(f"{settings.API_V1_STR}/items/", headers=headers)
        assert response.status_code == 403


class TestTenantAssignment:
    """Test automatic tenant assignment (AC 3, 7)."""

    def test_registered_user_gets_default_tenant(self, client: TestClient, db: Session):
        """New user registration assigns default tenant."""
        email = f"new-user-{uuid.uuid4().hex[:8]}@example.com"
        response = client.post(
            f"{settings.API_V1_STR}/users/signup",
            json={
                "email": email,
                "password": "password123",
                "fullName": "Test User",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "tenantId" in data
        assert data["tenantId"] == str(DEFAULT_TENANT_ID)

    def test_item_created_gets_correct_tenant_id(
        self, client: TestClient, db: Session
    ):
        """New item gets tenant_id from the authenticated user's context."""
        login_data = {
            "username": settings.FIRST_SUPERUSER,
            "password": settings.FIRST_SUPERUSER_PASSWORD,
        }
        r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

        response = client.post(
            f"{settings.API_V1_STR}/items/",
            headers=headers,
            json={"title": "Tenant Test Item", "description": "Test"},
        )
        assert response.status_code == 200

        # Verify via DB that the item has the correct tenant_id
        from app.models import Item

        item_id = uuid.UUID(response.json()["id"])
        with Session(db.get_bind()) as session:
            item = session.get(Item, item_id)
            assert item is not None
            assert item.tenant_id == DEFAULT_TENANT_ID


class TestDefaultTenant:
    """Test default tenant creation and management (AC 5)."""

    def test_default_tenant_exists(self, db: Session):
        """Default tenant should exist after init_db."""
        tenant = get_or_create_default_tenant(session=db)
        assert tenant is not None
        assert tenant.id == DEFAULT_TENANT_ID
        assert tenant.slug == "default"
        assert tenant.name == "Default"
        assert tenant.is_active is True


class TestTenantModelBaseClass:
    """Test TenantModel provides required fields (AC 4)."""

    def test_tenant_model_fields(self):
        """Verify TenantModel base class provides expected fields."""
        from app.models.base import UUIDMixin, TimestampMixin, TenantMixin

        assert hasattr(UUIDMixin, "__annotations__")
        assert "id" in UUIDMixin.__annotations__

        assert hasattr(TimestampMixin, "__annotations__")
        assert "created_at" in TimestampMixin.__annotations__
        assert "updated_at" in TimestampMixin.__annotations__

        assert hasattr(TenantMixin, "__annotations__")
        assert "tenant_id" in TenantMixin.__annotations__
