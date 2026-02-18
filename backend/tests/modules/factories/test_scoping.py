"""
Factory data scoping enforcement tests (AC 1, 2, 4).

Tests that get_factory_ids() dependency function correctly returns:
- None for superusers (bypass scoping)
- None for company-level roles (Admin, Operations Manager)
- list[UUID] for factory-level roles (filtered by assigned factories)
- [] for factory-level roles with no assignments
"""
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.api.deps import get_factory_ids, _COMPANY_LEVEL_ROLES
from app.modules.factories.models import Factory, UserFactory
from app.modules.factories.schemas import FactoryCreate
from app.modules.factories.service import (
    assign_factories_to_user,
    create_factory,
)
from app.modules.roles.models import Role
from app.modules.roles.schemas import PermissionUpdate, RoleCreate
from app.modules.roles.service import assign_role_to_user, create_role
from app.modules.tenants.service import get_or_create_default_tenant
from app.modules.users.schemas import UserCreate
from app.modules.users.service import create_user


def test_get_factory_ids_returns_none_for_superuser(db: Session) -> None:
    """Superusers bypass factory scoping — get_factory_ids returns None."""
    from app.models import User
    from app.core.config import settings as s

    su = db.exec(select(User).where(User.email == s.FIRST_SUPERUSER)).first()
    assert su is not None
    assert su.is_superuser is True

    # Actually call the dependency function
    result = get_factory_ids(session=db, current_user=su)
    assert result is None


def test_get_factory_ids_returns_none_for_company_level_roles(db: Session) -> None:
    """Admin and Operations Manager roles return None (no factory filter)."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    # Create an Admin role user
    admin_role = db.exec(
        select(Role)
        .where(Role.tenant_id == tenant.id)
        .where(Role.name == "Admin")
    ).first()
    assert admin_role is not None

    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"admin_scope_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    assign_role_to_user(session=db, user_id=user.id, role_id=admin_role.id)
    db.refresh(user)

    # Actually call the dependency function
    result = get_factory_ids(session=db, current_user=user)
    assert result is None


def test_get_factory_ids_returns_list_for_factory_level_roles(db: Session) -> None:
    """Factory-level roles return their assigned factory IDs."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    # Create a QC Inspector (factory-level) user
    qc_role = db.exec(
        select(Role)
        .where(Role.tenant_id == tenant.id)
        .where(Role.name == "QC Inspector")
    ).first()
    assert qc_role is not None

    factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Scope Factory {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"qc_scope_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    assign_role_to_user(session=db, user_id=user.id, role_id=qc_role.id)
    assign_factories_to_user(
        session=db,
        user_id=user.id,
        factory_ids=[factory.id],
        tenant_id=tenant.id,
    )
    db.refresh(user)

    # Actually call the dependency function
    result = get_factory_ids(session=db, current_user=user)
    assert result is not None
    assert factory.id in result
    assert len(result) == 1


def test_factory_scoped_user_sees_only_assigned_factory_data(db: Session) -> None:
    """AC 1, 4: Factory-scoped user's get_factory_ids only returns assigned factories."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory_a = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Factory A {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    factory_b = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Factory B {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"scoped_user_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    # Assign only to factory_a
    assign_factories_to_user(
        session=db,
        user_id=user.id,
        factory_ids=[factory_a.id],
        tenant_id=tenant.id,
    )
    db.refresh(user)

    # Call get_factory_ids and verify filtering
    result = get_factory_ids(session=db, current_user=user)
    assert result is not None
    assert factory_a.id in result
    assert factory_b.id not in result


def test_company_level_user_sees_all_factories(db: Session) -> None:
    """AC 2: Company-level users get None from get_factory_ids (no factory filter)."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    admin_role = db.exec(
        select(Role)
        .where(Role.tenant_id == tenant.id)
        .where(Role.name == "Admin")
    ).first()
    assert admin_role is not None

    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"company_user_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    assign_role_to_user(session=db, user_id=user.id, role_id=admin_role.id)
    db.refresh(user)

    # Company-level role → None (sees all factories)
    result = get_factory_ids(session=db, current_user=user)
    assert result is None


def test_user_with_no_factory_assignment_gets_empty_list(db: Session) -> None:
    """Factory-scoped user with no assignments returns empty list from get_factory_ids."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    qc_role = db.exec(
        select(Role)
        .where(Role.tenant_id == tenant.id)
        .where(Role.name == "QC Inspector")
    ).first()
    assert qc_role is not None

    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"no_factory_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    assign_role_to_user(session=db, user_id=user.id, role_id=qc_role.id)
    db.refresh(user)

    # No factories assigned → empty list
    result = get_factory_ids(session=db, current_user=user)
    assert result is not None
    assert result == []


def test_cross_factory_data_access_prevented(db: Session) -> None:
    """AC 4: Query layer should NOT return data from factories not in user's list."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory_x = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Factory X {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    factory_y = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Factory Y {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"access_test_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    # Assign to X only
    assign_factories_to_user(
        session=db,
        user_id=user.id,
        factory_ids=[factory_x.id],
        tenant_id=tenant.id,
    )
    db.refresh(user)

    # Use actual get_factory_ids to get the scoped list
    user_factory_ids = get_factory_ids(session=db, current_user=user)
    assert user_factory_ids is not None
    assert factory_y.id not in user_factory_ids

    # Simulate the domain query pattern: WHERE factory_id IN (user_factory_ids)
    all_factories = db.exec(
        select(Factory).where(Factory.tenant_id == tenant.id)
    ).all()
    visible = [f for f in all_factories if f.id in user_factory_ids]

    visible_ids = [f.id for f in visible]
    assert factory_x.id in visible_ids
    assert factory_y.id not in visible_ids
