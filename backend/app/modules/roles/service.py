import uuid
from typing import Sequence

from sqlmodel import Session, select

from app.core.exceptions import AppHTTPException
from app.modules.roles.models import Role, RolePermission
from app.modules.roles.schemas import RoleCreate, RoleUpdate, PermissionUpdate
from app.modules.users.models import User


# Module names for permissions (PLATFORM_MODULES constant)
PLATFORM_MODULES = ["color_lab", "quality_control", "delay_predictor", "dashboard", "alerts"]


# Default roles with their permission matrices
DEFAULT_ROLES = {
    'Admin': {
        'description': 'Full system access - can manage users, configure roles, and access all modules',
        'permissions': ['color_lab', 'quality_control', 'delay_predictor', 'dashboard', 'alerts'],
        'is_default': True,
    },
    'Factory Supervisor': {
        'description': 'Supervisory access to all operational modules',
        'permissions': ['color_lab', 'quality_control', 'delay_predictor', 'dashboard', 'alerts'],
        'is_default': True,
    },
    'QC Inspector': {
        'description': 'Quality Control specialist - QC module and dashboard access',
        'permissions': ['quality_control', 'dashboard', 'alerts'],
        'is_default': True,
    },
    'Color Lab Technician': {
        'description': 'Color Lab specialist - Color Lab module and dashboard access',
        'permissions': ['color_lab', 'dashboard', 'alerts'],
        'is_default': True,
    },
    'Production Planner': {
        'description': 'Production planning specialist - Delay Predictor and dashboard access',
        'permissions': ['delay_predictor', 'dashboard', 'alerts'],
        'is_default': True,
    },
}


def create_role(
    *, session: Session, role_create: RoleCreate, tenant_id: uuid.UUID
) -> Role:
    """Create a new role with optional permissions."""
    # Create role directly (avoid model_validate which would include 'permissions' field)
    db_role = Role(
        tenant_id=tenant_id,
        name=role_create.name,
        description=role_create.description,
        is_default=role_create.is_default,
    )
    session.add(db_role)
    session.flush()  # Flush to get the role ID

    # Create permissions if provided
    for perm in role_create.permissions:
        db_perm = RolePermission(
            role_id=db_role.id,
            module_name=perm.module_name,
            has_access=perm.has_access,
        )
        session.add(db_perm)

    session.commit()
    session.refresh(db_role)
    return db_role


def get_role_by_id(*, session: Session, role_id: uuid.UUID) -> Role | None:
    """Get a role by ID."""
    return session.get(Role, role_id)


def get_roles_by_tenant(*, session: Session, tenant_id: uuid.UUID) -> Sequence[Role]:
    """Get all roles for a specific tenant."""
    statement = select(Role).where(Role.tenant_id == tenant_id).order_by(Role.name)
    roles = session.exec(statement).all()
    return roles


def update_role(*, session: Session, db_role: Role, role_in: RoleUpdate) -> Role:
    """Update role name and/or description (not permissions)."""
    role_data = role_in.model_dump(exclude_unset=True)
    db_role.sqlmodel_update(role_data)
    session.add(db_role)
    session.commit()
    session.refresh(db_role)
    return db_role


def delete_role(*, session: Session, db_role: Role) -> None:
    """Delete a role (only if not a default role)."""
    if db_role.is_default:
        raise AppHTTPException(
            status_code=400,
            detail="Cannot delete default roles",
            code="CANNOT_DELETE_DEFAULT_ROLE",
        )
    session.delete(db_role)
    session.commit()


def get_user_permissions(*, session: Session, user_id: uuid.UUID) -> list[str]:
    """
    Get list of module names the user has access to.
    Resolves through: user -> role -> role_permissions.
    Returns empty list if user has no role.
    """
    # Get user with role relationship
    user = session.get(User, user_id)
    if not user or not user.role_id:
        return []

    # Get role permissions
    statement = (
        select(RolePermission)
        .where(RolePermission.role_id == user.role_id)
        .where(RolePermission.has_access == True)  # noqa: E712
    )
    permissions = session.exec(statement).all()

    return [perm.module_name for perm in permissions]


def update_role_permissions(
    *, session: Session, role_id: uuid.UUID, permissions: list[PermissionUpdate]
) -> None:
    """
    Update role's module permissions.
    Creates or updates permission records for the given modules.
    """
    for perm_update in permissions:
        # Check if permission already exists
        statement = (
            select(RolePermission)
            .where(RolePermission.role_id == role_id)
            .where(RolePermission.module_name == perm_update.module_name)
        )
        existing = session.exec(statement).first()

        if existing:
            # Update existing permission
            existing.has_access = perm_update.has_access
            session.add(existing)
        else:
            # Create new permission
            new_perm = RolePermission(
                role_id=role_id,
                module_name=perm_update.module_name,
                has_access=perm_update.has_access,
            )
            session.add(new_perm)

    session.commit()


def assign_role_to_user(
    *, session: Session, user_id: uuid.UUID, role_id: uuid.UUID
) -> User:
    """
    Assign a role to a user.
    Validates that the role and user are in the same tenant.
    """
    user = session.get(User, user_id)
    if not user:
        raise AppHTTPException(
            status_code=404,
            detail="User not found",
            code="USER_NOT_FOUND",
        )

    role = session.get(Role, role_id)
    if not role:
        raise AppHTTPException(
            status_code=404,
            detail="Role not found",
            code="ROLE_NOT_FOUND",
        )

    # Validate same tenant
    if user.tenant_id != role.tenant_id:
        raise AppHTTPException(
            status_code=400,
            detail="Cannot assign role from different tenant",
            code="CROSS_TENANT_ROLE_ASSIGNMENT",
        )

    user.role_id = role_id
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def seed_default_roles(*, session: Session, tenant_id: uuid.UUID) -> None:
    """
    Seed default roles and permissions for a tenant (idempotent).
    Skips roles that already exist for this tenant.
    """
    for role_name, role_data in DEFAULT_ROLES.items():
        # Check if role already exists
        statement = (
            select(Role)
            .where(Role.tenant_id == tenant_id)
            .where(Role.name == role_name)
        )
        existing_role = session.exec(statement).first()

        if existing_role:
            # Role already exists, skip
            continue

        # Create role
        db_role = Role(
            tenant_id=tenant_id,
            name=role_name,
            description=role_data['description'],
            is_default=role_data['is_default'],
        )
        session.add(db_role)
        session.flush()  # Get the role ID

        # Create permissions for all modules
        for module in PLATFORM_MODULES:
            has_access = module in role_data['permissions']
            db_perm = RolePermission(
                role_id=db_role.id,
                module_name=module,
                has_access=has_access,
            )
            session.add(db_perm)

    session.commit()
