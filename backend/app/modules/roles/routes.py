import uuid
from typing import Any

from fastapi import APIRouter

from app.api.deps import (
    AdminOrSuperuser,
    CurrentTenantId,
    SessionDep,
)
from app.core.exceptions import AppHTTPException
from app.models.base import Message
from app.modules.roles.schemas import (
    PermissionUpdate,
    RoleCreate,
    RolePermissionPublic,
    RolePublic,
    RoleUpdate,
    RoleWithPermissions,
)
from app.modules.roles.service import (
    create_role,
    delete_role,
    get_role_by_id,
    get_roles_by_tenant,
    update_role,
    update_role_permissions,
)


router = APIRouter(prefix="/roles", tags=["roles"])


@router.get("/", response_model=list[RoleWithPermissions])
def list_roles(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
) -> Any:
    """
    List all roles for the current tenant.
    Admin or superuser only (AC 2).
    """
    roles = get_roles_by_tenant(session=session, tenant_id=current_tenant_id)

    result = []
    for role in roles:
        permissions = [
            RolePermissionPublic(
                module_name=perm.module_name,
                has_access=perm.has_access,
            )
            for perm in role.permissions
        ]
        role_with_perms = RoleWithPermissions(
            id=role.id,
            tenant_id=role.tenant_id,
            name=role.name,
            description=role.description,
            is_default=role.is_default,
            created_at=role.created_at,
            updated_at=role.updated_at,
            permissions=permissions,
        )
        result.append(role_with_perms)

    return result


@router.post("/", response_model=RoleWithPermissions)
def create_role_endpoint(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    role_in: RoleCreate,
) -> Any:
    """
    Create a new role with permissions.
    Admin or superuser only (AC 2).
    """
    role = create_role(session=session, role_create=role_in, tenant_id=current_tenant_id)

    permissions = [
        RolePermissionPublic(
            module_name=perm.module_name,
            has_access=perm.has_access,
        )
        for perm in role.permissions
    ]

    return RoleWithPermissions(
        id=role.id,
        tenant_id=role.tenant_id,
        name=role.name,
        description=role.description,
        is_default=role.is_default,
        created_at=role.created_at,
        updated_at=role.updated_at,
        permissions=permissions,
    )


@router.put("/{role_id}", response_model=RolePublic)
def update_role_endpoint(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    role_id: uuid.UUID,
    role_in: RoleUpdate,
) -> Any:
    """
    Update role name/description.
    Admin or superuser only (AC 2).
    """
    db_role = get_role_by_id(session=session, role_id=role_id)
    if not db_role or db_role.tenant_id != current_tenant_id:
        raise AppHTTPException(status_code=404, detail="Role not found", code="ROLE_NOT_FOUND")

    updated_role = update_role(session=session, db_role=db_role, role_in=role_in)
    return updated_role


@router.put("/{role_id}/permissions", response_model=Message)
def update_role_permissions_endpoint(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    role_id: uuid.UUID,
    permissions: list[PermissionUpdate],
) -> Any:
    """
    Update role's module permissions.
    Admin or superuser only (AC 2).
    """
    db_role = get_role_by_id(session=session, role_id=role_id)
    if not db_role or db_role.tenant_id != current_tenant_id:
        raise AppHTTPException(status_code=404, detail="Role not found", code="ROLE_NOT_FOUND")

    update_role_permissions(session=session, role_id=role_id, permissions=permissions)
    return Message(message="Permissions updated successfully")


@router.delete("/{role_id}", response_model=Message)
def delete_role_endpoint(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    role_id: uuid.UUID,
) -> Any:
    """
    Delete a role (only non-default roles).
    Admin or superuser only (AC 2).
    """
    db_role = get_role_by_id(session=session, role_id=role_id)
    if not db_role or db_role.tenant_id != current_tenant_id:
        raise AppHTTPException(status_code=404, detail="Role not found", code="ROLE_NOT_FOUND")

    delete_role(session=session, db_role=db_role)
    return Message(message="Role deleted successfully")
