"""
Factory service unit tests (AC 5, 6).
"""
import uuid

import pytest
from sqlmodel import Session

from app.core.exceptions import AppHTTPException
from app.modules.factories.models import Factory, UserFactory
from app.modules.factories.schemas import FactoryCreate, FactoryUpdate
from app.modules.factories.service import (
    assign_factories_to_user,
    create_factory,
    delete_factory,
    get_factories_by_tenant,
    get_factory_by_id,
    update_factory,
)
from app.modules.tenants.service import get_or_create_default_tenant
from app.modules.users.schemas import UserCreate
from app.modules.users.service import create_user


def test_create_factory(db: Session) -> None:
    """AC 6: Factory is created with correct fields."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Service Test {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )

    assert factory.id is not None
    assert factory.name == f"Service Test {unique}"
    assert factory.status == "ACTIVE"
    assert factory.tenant_id == tenant.id


def test_get_factories_by_tenant(db: Session) -> None:
    """AC 3: Retrieves factories scoped to tenant."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Tenant Test {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )

    factories = get_factories_by_tenant(session=db, tenant_id=tenant.id)
    factory_ids = [f.id for f in factories]
    assert factory.id in factory_ids


def test_assign_user_to_factory(db: Session) -> None:
    """AC 5: User can be assigned to a factory."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Assignment Test {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"factory_assign_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )

    assigned_ids = assign_factories_to_user(
        session=db,
        user_id=user.id,
        factory_ids=[factory.id],
        tenant_id=tenant.id,
    )

    assert factory.id in assigned_ids


def test_assign_user_to_multiple_factories(db: Session) -> None:
    """AC 5: User can be assigned to multiple factories."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory1 = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Multi A {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    factory2 = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Multi B {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"multi_factory_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )

    assigned_ids = assign_factories_to_user(
        session=db,
        user_id=user.id,
        factory_ids=[factory1.id, factory2.id],
        tenant_id=tenant.id,
    )

    assert factory1.id in assigned_ids
    assert factory2.id in assigned_ids
    assert len(assigned_ids) == 2


def test_cross_tenant_factory_assignment_prevented(db: Session) -> None:
    """AC 5: Cannot assign factories from another tenant to a user."""
    from app.modules.tenants.models import Tenant as TenantModel

    unique = uuid.uuid4().hex[:8]
    tenant_a = get_or_create_default_tenant(session=db)

    # Create a second tenant (slug required by NOT NULL constraint)
    other_tenant = TenantModel(
        name=f"Other Tenant {unique}",
        slug=f"other-tenant-{unique}",
        is_active=True,
    )
    db.add(other_tenant)
    db.commit()
    db.refresh(other_tenant)

    # Create factory in other tenant
    other_factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Other Factory {unique}", status="ACTIVE"),
        tenant_id=other_tenant.id,
    )

    # Create user in tenant_a
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"cross_tenant_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant_a.id,
    )

    # Attempt to assign cross-tenant factory
    with pytest.raises(AppHTTPException) as exc_info:
        assign_factories_to_user(
            session=db,
            user_id=user.id,
            factory_ids=[other_factory.id],
            tenant_id=tenant_a.id,
        )

    assert exc_info.value.status_code == 400
    assert exc_info.value.code == "CROSS_TENANT_FACTORY_ASSIGNMENT"


def test_delete_factory_with_users_raises_error(db: Session) -> None:
    """AC 6: Cannot delete factory with assigned users."""
    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)

    factory = create_factory(
        session=db,
        factory_create=FactoryCreate(name=f"Delete Block {unique}", status="ACTIVE"),
        tenant_id=tenant.id,
    )
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"del_block_{unique}@example.com",
            password="TestPass1!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    assign_factories_to_user(
        session=db,
        user_id=user.id,
        factory_ids=[factory.id],
        tenant_id=tenant.id,
    )

    with pytest.raises(AppHTTPException) as exc_info:
        delete_factory(session=db, db_factory=factory)

    assert exc_info.value.status_code == 400
    assert exc_info.value.code == "FACTORY_HAS_USERS"
