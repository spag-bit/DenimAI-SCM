import uuid
from collections.abc import Generator
from typing import Annotated, Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from sqlmodel import Session

from app.core import security
from app.core.config import settings
from app.core.db import engine
from app.core.exceptions import AppHTTPException
from app.modules.auth.schemas import TokenPayload
from app.modules.tenants.models import Tenant
from app.modules.tenants.service import get_tenant_by_id
from app.modules.users.models import User
from app.modules.roles.service import get_user_permissions

# Company-level roles bypass factory filtering and see all factories within their tenant.
_COMPANY_LEVEL_ROLES = frozenset({"Admin", "Operations Manager"})

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/login/access-token"
)


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]
TokenDep = Annotated[str, Depends(reusable_oauth2)]


def get_token_payload(token: TokenDep) -> TokenPayload:
    """Decode JWT and return validated payload."""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[security.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except (InvalidTokenError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    return token_data


TokenPayloadDep = Annotated[TokenPayload, Depends(get_token_payload)]


def get_current_tenant_id(token_payload: TokenPayloadDep) -> uuid.UUID:
    """Extract tenant_id from JWT payload."""
    if not token_payload.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant context not found in token",
        )
    try:
        return uuid.UUID(token_payload.tenant_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid tenant_id format",
        )


CurrentTenantId = Annotated[uuid.UUID, Depends(get_current_tenant_id)]


def get_current_tenant(
    session: SessionDep, tenant_id: CurrentTenantId
) -> Tenant:
    """Resolve full Tenant object from database."""
    tenant = get_tenant_by_id(session=session, tenant_id=tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    if not tenant.is_active:
        raise HTTPException(status_code=400, detail="Tenant is inactive")
    return tenant


CurrentTenant = Annotated[Tenant, Depends(get_current_tenant)]


def get_current_user(
    session: SessionDep, token_payload: TokenPayloadDep
) -> User:
    """Get the current authenticated user from JWT."""
    if token_payload.type != "access":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    user = session.get(User, token_payload.sub)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def get_current_active_superuser(current_user: CurrentUser) -> User:
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="The user doesn't have enough privileges"
        )
    return current_user


def get_current_admin_or_superuser(
    session: SessionDep, current_user: CurrentUser
) -> User:
    """
    Dependency that allows superusers AND users with the 'Admin' role.
    Used for role management and user-role assignment endpoints (AC 2, 6).
    """
    if current_user.is_superuser:
        return current_user
    if current_user.role_id:
        from app.modules.roles.models import Role as RoleModel

        role = session.get(RoleModel, current_user.role_id)
        if role and role.name == "Admin":
            return current_user
    raise AppHTTPException(
        status_code=403,
        detail="Insufficient privileges",
        code="INSUFFICIENT_PRIVILEGES",
    )


AdminOrSuperuser = Annotated[User, Depends(get_current_admin_or_superuser)]


def get_current_user_permissions(
    session: SessionDep, current_user: CurrentUser
) -> list[str]:
    """
    Get list of module names the current user has access to.
    Resolves permissions from the user's role.
    """
    return get_user_permissions(session=session, user_id=current_user.id)


CurrentUserPermissions = Annotated[list[str], Depends(get_current_user_permissions)]


def get_factory_ids(
    session: SessionDep,
    current_user: CurrentUser,
) -> list[uuid.UUID] | None:
    """
    Resolve factory IDs for the current user's data scoping.

    Factory Scoping Logic:
    - Superusers: return None (see all factories in all tenants)
    - Company-level roles (Admin, Operations Manager): return None (see all tenant factories)
    - Factory-level roles (QC Inspector, Color Lab Technician, Production Planner,
      Factory Supervisor): return list of assigned factory IDs

    Returns:
        None  → no factory filter (company-level or superuser)
        []    → factory-scoped user with no assignments (sees empty results)
        [uuid, ...] → factory-scoped user with specific factory assignments
    """
    # Superuser bypass: sees all factories
    if current_user.is_superuser:
        return None

    # Determine role
    if current_user.role_id:
        from app.modules.roles.models import Role as RoleModel

        role = session.get(RoleModel, current_user.role_id)
        if role and role.name in _COMPANY_LEVEL_ROLES:
            # Company-level role: no factory filter
            return None

    # Factory-level role (or no role): return assigned factory IDs
    session.refresh(current_user, attribute_names=["factories"])
    return [f.id for f in current_user.factories]


# Type alias for the factory IDs dependency
CurrentUserFactories = Annotated[list[uuid.UUID] | None, Depends(get_factory_ids)]


def require_permission(module_name: str) -> Callable:
    """
    FastAPI dependency factory for RBAC permission checking.

    Usage:
        @router.get("/color-lab", dependencies=[Depends(require_permission("color_lab"))])

    RBAC Flow:
    1. Superusers bypass permission checks (always allowed)
    2. Load user's role from DB
    3. Load role's permissions
    4. Check if module_name has has_access=True
    5. Raise 403 if denied

    Permission checks always resolve from DB (no caching), so changes take effect
    immediately without token refresh.
    """

    def permission_checker(
        session: SessionDep,
        current_user: CurrentUser,
    ) -> None:
        # Superuser bypass - always grant access
        if current_user.is_superuser:
            return

        # Get user's permissions
        user_permissions = get_user_permissions(session=session, user_id=current_user.id)

        # Check if user has permission for this module
        if module_name not in user_permissions:
            raise AppHTTPException(
                status_code=403,
                detail="Insufficient permissions",
                code="PERMISSION_DENIED",
            )

    return permission_checker
