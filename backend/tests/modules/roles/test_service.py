"""
Tests for role service layer functions.
"""
import uuid

from sqlmodel import Session, func, select

from app.modules.roles.models import Role, RolePermission
from app.modules.roles.schemas import RoleCreate, PermissionUpdate
from app.modules.roles.service import (
    assign_role_to_user,
    create_role,
    get_user_permissions,
    seed_default_roles,
)
from app.modules.tenants.service import get_or_create_default_tenant


def test_seed_default_roles_creates_five_roles(db: Session) -> None:
    """AC 5: Default roles should be seeded for a tenant."""
    tenant = get_or_create_default_tenant(session=db)
    seed_default_roles(session=db, tenant_id=tenant.id)

    statement = select(Role).where(Role.tenant_id == tenant.id)
    roles = db.exec(statement).all()
    role_names = {role.name for role in roles}

    expected_names = {
        "Admin",
        "Factory Supervisor",
        "QC Inspector",
        "Color Lab Technician",
        "Production Planner",
    }
    assert expected_names.issubset(role_names)

    for role in roles:
        if role.name in expected_names:
            perms = db.exec(
                select(RolePermission).where(RolePermission.role_id == role.id)
            ).all()
            assert len(perms) == 5


def test_seed_default_roles_is_idempotent(db: Session) -> None:
    """AC 5: Seeding should be idempotent (safe to run multiple times)."""
    tenant = get_or_create_default_tenant(session=db)

    seed_default_roles(session=db, tenant_id=tenant.id)
    first_count = db.exec(
        select(func.count()).select_from(Role).where(Role.tenant_id == tenant.id)
    ).one()

    seed_default_roles(session=db, tenant_id=tenant.id)
    second_count = db.exec(
        select(func.count()).select_from(Role).where(Role.tenant_id == tenant.id)
    ).one()

    assert first_count == second_count


def test_get_user_permissions_returns_correct_modules(db: Session) -> None:
    """Verify get_user_permissions resolves the correct module names via user→role→permissions."""
    from app.modules.users.schemas import UserCreate
    from app.modules.users.service import create_user

    tenant = get_or_create_default_tenant(session=db)
    unique = uuid.uuid4().hex[:8]

    role_create = RoleCreate(
        name=f"Permissions Role {unique}",
        description="For testing permission resolution",
        is_default=False,
        permissions=[
            PermissionUpdate(module_name="dashboard", has_access=True),
            PermissionUpdate(module_name="alerts", has_access=True),
            PermissionUpdate(module_name="color_lab", has_access=False),
        ],
    )
    role = create_role(session=db, role_create=role_create, tenant_id=tenant.id)

    user_create = UserCreate(
        email=f"perms_test_{unique}@example.com",
        password="Test1234!",
        is_active=True,
        is_superuser=False,
    )
    user = create_user(session=db, user_create=user_create, tenant_id=tenant.id)
    assign_role_to_user(session=db, user_id=user.id, role_id=role.id)

    permissions = get_user_permissions(session=db, user_id=user.id)

    assert "dashboard" in permissions
    assert "alerts" in permissions
    assert "color_lab" not in permissions


def test_assign_role_to_user(db: Session) -> None:
    """AC 6: Test role assignment to user."""
    from app.modules.users.schemas import UserCreate
    from app.modules.users.service import create_user

    tenant = get_or_create_default_tenant(session=db)
    unique = uuid.uuid4().hex[:8]

    role_create = RoleCreate(
        name=f"Assignment Role {unique}",
        description="For testing role assignment",
        is_default=False,
        permissions=[],
    )
    role = create_role(session=db, role_create=role_create, tenant_id=tenant.id)

    user_create = UserCreate(
        email=f"assign_test_{unique}@example.com",
        password="Test1234!",
        is_active=True,
        is_superuser=False,
    )
    user = create_user(session=db, user_create=user_create, tenant_id=tenant.id)

    assert user.role_id is None

    updated_user = assign_role_to_user(session=db, user_id=user.id, role_id=role.id)
    assert updated_user.role_id == role.id
    db.refresh(user)
    assert user.role_id == role.id
