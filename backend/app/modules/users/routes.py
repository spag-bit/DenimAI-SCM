import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import col, delete, func, select

from app.api.deps import (
    AdminOrSuperuser,
    CurrentTenantId,
    CurrentUser,
    SessionDep,
    get_current_active_superuser,
)
from app.core.config import settings
from app.core.security import get_password_hash, verify_password
from app.models import Item
from app.models.base import Message
from app.modules.users.models import User
from app.modules.users.schemas import (
    RoleAssignmentRequest,
    UpdatePassword,
    UserCreate,
    UserCreateByAdmin,
    UserPublic,
    UserRegister,
    UsersPublic,
    UsersPublicPaginated,
    UserUpdate,
    UserUpdateByAdmin,
    UserUpdateMe,
)
from app.modules.users.service import (
    create_user,
    create_user_by_admin,
    deactivate_user,
    get_user_by_email,
    get_users_by_tenant,
    update_user,
    update_user_by_admin,
)
from app.modules.tenants.service import (
    DEFAULT_TENANT_ID,
    get_or_create_default_tenant,
)
from app.modules.roles.service import assign_role_to_user, get_user_permissions
from app.modules.factories.schemas import FactoryAssignmentRequest
from app.modules.factories.service import assign_factories_to_user
from app.services.audit import AuditService
from app.utils import generate_new_account_email, send_email


router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/",
    dependencies=[Depends(get_current_active_superuser)],
    response_model=UsersPublic,
)
def read_users(
    session: SessionDep, skip: int = 0, limit: int = 100
) -> Any:
    """
    Retrieve users. Superuser sees all users across tenants.
    """
    count_statement = select(func.count()).select_from(User)
    count = session.exec(count_statement).one()

    statement = (
        select(User).order_by(col(User.created_at).desc()).offset(skip).limit(limit)
    )
    users = session.exec(statement).all()

    return UsersPublic(data=users, count=count)


@router.post(
    "/", dependencies=[Depends(get_current_active_superuser)], response_model=UserPublic
)
def create_user_endpoint(
    *, session: SessionDep, user_in: UserCreate, current_tenant_id: CurrentTenantId
) -> Any:
    """
    Create new user. (Superuser only)
    Creates user in the current tenant context.
    """
    user = get_user_by_email(
        session=session, email=user_in.email, tenant_id=current_tenant_id
    )
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )

    user = create_user(
        session=session, user_create=user_in, tenant_id=current_tenant_id
    )
    if settings.emails_enabled and user_in.email:
        email_data = generate_new_account_email(
            email_to=user_in.email, username=user_in.email, password=user_in.password
        )
        send_email(
            email_to=user_in.email,
            subject=email_data.subject,
            html_content=email_data.html_content,
        )
    return user


@router.patch("/me", response_model=UserPublic)
def update_user_me(
    *, session: SessionDep, user_in: UserUpdateMe, current_user: CurrentUser
) -> Any:
    """
    Update own user.
    """
    if user_in.email:
        existing_user = get_user_by_email(
            session=session, email=user_in.email, tenant_id=current_user.tenant_id
        )
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=409, detail="User with this email already exists"
            )
    user_data = user_in.model_dump(exclude_unset=True)
    current_user.sqlmodel_update(user_data)
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return current_user


@router.patch("/me/password", response_model=Message)
def update_password_me(
    *, session: SessionDep, body: UpdatePassword, current_user: CurrentUser
) -> Any:
    """
    Update own password.
    """
    verified, _ = verify_password(body.current_password, current_user.hashed_password)
    if not verified:
        raise HTTPException(status_code=400, detail="Incorrect password")
    if body.current_password == body.new_password:
        raise HTTPException(
            status_code=400, detail="New password cannot be the same as the current one"
        )
    hashed_password = get_password_hash(body.new_password)
    current_user.hashed_password = hashed_password
    session.add(current_user)
    session.commit()
    return Message(message="Password updated successfully")


@router.get("/me", response_model=UserPublic)
def read_user_me(current_user: CurrentUser) -> Any:
    """
    Get current user.
    """
    return current_user


@router.get("/me/permissions")
def read_user_permissions(
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Get current user's accessible modules.
    Superusers get all modules (AC 7). Other users resolve via role permissions (AC 1).
    """
    if current_user.is_superuser:
        from app.modules.roles.service import PLATFORM_MODULES
        return {"permissions": PLATFORM_MODULES}
    permissions = get_user_permissions(session=session, user_id=current_user.id)
    return {"permissions": permissions}


@router.delete("/me", response_model=Message)
def delete_user_me(session: SessionDep, current_user: CurrentUser) -> Any:
    """
    Delete own user.
    """
    if current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="Super users are not allowed to delete themselves"
        )
    session.delete(current_user)
    session.commit()
    return Message(message="User deleted successfully")


@router.post("/signup", response_model=UserPublic)
def register_user(session: SessionDep, request: Request, user_in: UserRegister) -> Any:
    """
    Create new user without the need to be logged in.
    New users are assigned to the default tenant for MVP.
    """
    ip_address = request.client.host if request.client else None

    # Get or create the default tenant for new registrations
    default_tenant = get_or_create_default_tenant(session=session)

    user = get_user_by_email(
        session=session, email=user_in.email, tenant_id=default_tenant.id
    )
    if user:
        AuditService.log(
            session,
            action="user.register.failed",
            resource_type="user",
            details={"email": user_in.email, "reason": "duplicate_email"},
            ip_address=ip_address,
            tenant_id=default_tenant.id,
        )
        raise HTTPException(
            status_code=400,
            detail="Registration failed",
        )
    user_create = UserCreate.model_validate(user_in)
    user = create_user(
        session=session, user_create=user_create, tenant_id=default_tenant.id
    )
    AuditService.log(
        session,
        action="user.register.success",
        user_id=user.id,
        resource_type="user",
        resource_id=user.id,
        details={"email": user.email},
        ip_address=ip_address,
        tenant_id=default_tenant.id,
    )
    return user


@router.get("/{user_id}", response_model=UserPublic)
def read_user_by_id(
    user_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
    current_tenant_id: CurrentTenantId,
) -> Any:
    """
    Get a specific user by id.
    Cross-tenant access returns 404 for security (never reveals existence).
    """
    user = session.get(User, user_id)
    if user == current_user:
        return user
    if not current_user.is_superuser:
        # Non-superuser: can only see users in their tenant
        if user is None or user.tenant_id != current_tenant_id:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    # Superuser: can see all users
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch(
    "/{user_id}",
    dependencies=[Depends(get_current_active_superuser)],
    response_model=UserPublic,
)
def update_user_endpoint(
    *,
    session: SessionDep,
    user_id: uuid.UUID,
    user_in: UserUpdate,
) -> Any:
    """
    Update a user.
    """
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(
            status_code=404,
            detail="The user with this id does not exist in the system",
        )
    if user_in.email:
        existing_user = get_user_by_email(
            session=session, email=user_in.email, tenant_id=db_user.tenant_id
        )
        if existing_user and existing_user.id != user_id:
            raise HTTPException(
                status_code=409, detail="User with this email already exists"
            )

    db_user = update_user(session=session, db_user=db_user, user_in=user_in)
    return db_user


@router.patch("/{user_id}/role", response_model=UserPublic)
def assign_role_to_user_endpoint(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    user_id: uuid.UUID,
    request: Request,
    role_assignment: RoleAssignmentRequest,
) -> Any:
    """
    Assign a role to a user.
    Admin or superuser only (AC 6).
    Validates that the role and user are in the same tenant.
    """

    ip_address = request.client.host if request.client else None

    # Assign role (validation happens in service layer)
    updated_user = assign_role_to_user(
        session=session, user_id=user_id, role_id=role_assignment.role_id
    )

    # Audit log the role assignment
    AuditService.log(
        session,
        action="user.role.assigned",
        user_id=current_user.id,
        resource_type="user",
        resource_id=user_id,
        details={"role_id": str(role_assignment.role_id)},
        ip_address=ip_address,
        tenant_id=current_tenant_id,
    )

    return updated_user


@router.patch("/{user_id}/factories", response_model=UserPublic)
def assign_factories_to_user_endpoint(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    user_id: uuid.UUID,
    request: Request,
    factory_assignment: FactoryAssignmentRequest,
) -> Any:
    """
    Assign factories to a user (replaces existing assignments).
    Admin or superuser only (AC 5).
    Validates all factories belong to the same tenant as the user.
    """
    ip_address = request.client.host if request.client else None

    # Perform factory assignment (validation in service layer)
    assigned_factory_ids = assign_factories_to_user(
        session=session,
        user_id=user_id,
        factory_ids=factory_assignment.factory_ids,
        tenant_id=current_tenant_id,
    )

    # Audit log the factory assignment
    AuditService.log(
        session,
        action="user.factories.assigned",
        user_id=current_user.id,
        resource_type="user",
        resource_id=user_id,
        details={"factory_ids": [str(fid) for fid in assigned_factory_ids]},
        ip_address=ip_address,
        tenant_id=current_tenant_id,
    )

    # Return updated user
    updated_user = session.get(User, user_id)
    return updated_user


@router.delete("/{user_id}", dependencies=[Depends(get_current_active_superuser)])
def delete_user(
    session: SessionDep, current_user: CurrentUser, user_id: uuid.UUID
) -> Message:
    """
    Delete a user.
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user == current_user:
        raise HTTPException(
            status_code=403, detail="Super users are not allowed to delete themselves"
        )
    statement = delete(Item).where(col(Item.owner_id) == user_id)
    session.exec(statement)
    session.delete(user)
    session.commit()
    return Message(message="User deleted successfully")


# ---------------------------------------------------------------------------
# Admin User Management Endpoints (Story 1.5)
# ---------------------------------------------------------------------------

admin_router = APIRouter(prefix="/admin/users", tags=["admin-users"])


@admin_router.get("/", response_model=UsersPublicPaginated)
def admin_list_users(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    page: int = 1,
    limit: int = 20,
    factory_id: uuid.UUID | None = None,
) -> Any:
    """
    List all users for the current tenant (admin only).
    Supports pagination and optional factory filtering.
    """
    users, total = get_users_by_tenant(
        session=session,
        tenant_id=current_tenant_id,
        page=page,
        limit=limit,
        factory_id=factory_id,
    )
    return UsersPublicPaginated(items=users, total=total, page=page, limit=limit)


@admin_router.post("/", response_model=UserPublic, status_code=201)
def admin_create_user(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    request: Request,
    user_in: UserCreateByAdmin,
) -> Any:
    """
    Create a new user within the admin's tenant.
    Validates role and factories belong to the same tenant.
    """
    ip_address = request.client.host if request.client else None

    user = create_user_by_admin(
        session=session, user_in=user_in, tenant_id=current_tenant_id
    )

    AuditService.log(
        session,
        action="user.admin.created",
        user_id=current_user.id,
        resource_type="user",
        resource_id=user.id,
        details={"email": user.email, "role_id": str(user_in.role_id)},
        ip_address=ip_address,
        tenant_id=current_tenant_id,
    )

    return user


@admin_router.put("/{user_id}", response_model=UserPublic)
def admin_update_user(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    user_id: uuid.UUID,
    request: Request,
    user_in: UserUpdateByAdmin,
) -> Any:
    """
    Update a user's profile, role, factories, or active status.
    Validates user belongs to admin's tenant.
    """
    ip_address = request.client.host if request.client else None

    target_user = session.get(User, user_id)
    if not target_user or target_user.tenant_id != current_tenant_id:
        raise HTTPException(status_code=404, detail="User not found")

    updated_user = update_user_by_admin(
        session=session, user=target_user, user_in=user_in, tenant_id=current_tenant_id
    )

    AuditService.log(
        session,
        action="user.admin.updated",
        user_id=current_user.id,
        resource_type="user",
        resource_id=user_id,
        details=user_in.model_dump(exclude_unset=True, mode="json"),
        ip_address=ip_address,
        tenant_id=current_tenant_id,
    )

    return updated_user


@admin_router.delete("/{user_id}", status_code=204)
def admin_deactivate_user(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    user_id: uuid.UUID,
    request: Request,
) -> None:
    """
    Deactivate a user (soft delete). Admin cannot deactivate themselves.
    """
    ip_address = request.client.host if request.client else None

    if user_id == current_user.id:
        raise HTTPException(
            status_code=400, detail="Cannot deactivate your own account"
        )

    target_user = session.get(User, user_id)
    if not target_user or target_user.tenant_id != current_tenant_id:
        raise HTTPException(status_code=404, detail="User not found")

    deactivate_user(session=session, user=target_user)

    AuditService.log(
        session,
        action="user.admin.deactivated",
        user_id=current_user.id,
        resource_type="user",
        resource_id=user_id,
        details={"email": target_user.email},
        ip_address=ip_address,
        tenant_id=current_tenant_id,
    )
