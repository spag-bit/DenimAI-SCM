import uuid

from sqlmodel import Session, col, func, select

from app.core.exceptions import AppHTTPException
from app.core.security import get_password_hash, verify_password
from app.modules.users.models import User
from app.modules.users.schemas import (
    UserCreate,
    UserCreateByAdmin,
    UserUpdate,
    UserUpdateByAdmin,
)


def create_user(
    *, session: Session, user_create: UserCreate, tenant_id: uuid.UUID
) -> User:
    """Create a new user with tenant assignment."""
    db_obj = User.model_validate(
        user_create,
        update={
            "hashed_password": get_password_hash(user_create.password),
            "tenant_id": tenant_id,
        },
    )
    session.add(db_obj)
    session.commit()
    session.refresh(db_obj)
    return db_obj


def update_user(*, session: Session, db_user: User, user_in: UserUpdate) -> User:
    user_data = user_in.model_dump(exclude_unset=True)
    extra_data = {}
    if "password" in user_data:
        password = user_data["password"]
        hashed_password = get_password_hash(password)
        extra_data["hashed_password"] = hashed_password
    db_user.sqlmodel_update(user_data, update=extra_data)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user_by_email(
    *, session: Session, email: str, tenant_id: uuid.UUID | None = None
) -> User | None:
    """
    Get a user by email.
    If tenant_id is provided, scopes the search to that tenant.
    If tenant_id is None, searches across all tenants (superuser use case).
    """
    statement = select(User).where(User.email == email)
    if tenant_id is not None:
        statement = statement.where(User.tenant_id == tenant_id)
    session_user = session.exec(statement).first()
    return session_user


# ---------------------------------------------------------------------------
# Admin User Management (Story 1.5)
# ---------------------------------------------------------------------------


def _validate_role_tenant(
    session: Session, role_id: uuid.UUID, tenant_id: uuid.UUID
) -> None:
    """Validate that a role belongs to the given tenant."""
    from app.modules.roles.models import Role

    role = session.get(Role, role_id)
    if not role:
        raise AppHTTPException(
            status_code=404, detail="Role not found", code="ROLE_NOT_FOUND"
        )
    if role.tenant_id != tenant_id:
        raise AppHTTPException(
            status_code=400,
            detail="Role does not belong to this tenant",
            code="CROSS_TENANT_ASSIGNMENT",
        )


def _validate_factories_tenant(
    session: Session, factory_ids: list[uuid.UUID], tenant_id: uuid.UUID
) -> None:
    """Validate that all factories belong to the given tenant."""
    if not factory_ids:
        return
    from app.modules.factories.models import Factory

    factories = session.exec(
        select(Factory).where(Factory.id.in_(factory_ids))
    ).all()
    found_ids = {f.id for f in factories}
    for fid in factory_ids:
        if fid not in found_ids:
            raise AppHTTPException(
                status_code=404,
                detail=f"Factory {fid} not found",
                code="FACTORY_NOT_FOUND",
            )
    for f in factories:
        if f.tenant_id != tenant_id:
            raise AppHTTPException(
                status_code=400,
                detail="Factory does not belong to this tenant",
                code="CROSS_TENANT_ASSIGNMENT",
            )


def _set_user_factories(
    session: Session, user: User, factory_ids: list[uuid.UUID]
) -> None:
    """Replace a user's factory assignments."""
    from app.modules.factories.association import UserFactory

    # Remove existing
    existing = session.exec(
        select(UserFactory).where(UserFactory.user_id == user.id)
    ).all()
    for uf in existing:
        session.delete(uf)
    session.flush()

    # Add new
    for fid in factory_ids:
        session.add(UserFactory(user_id=user.id, factory_id=fid))


def create_user_by_admin(
    *,
    session: Session,
    user_in: UserCreateByAdmin,
    tenant_id: uuid.UUID,
) -> User:
    """
    Create a new user as an admin.
    Validates role and factories belong to the same tenant.
    """
    # Check email uniqueness within tenant
    existing = get_user_by_email(
        session=session, email=user_in.email, tenant_id=tenant_id
    )
    if existing:
        raise AppHTTPException(
            status_code=400,
            detail="A user with this email already exists in this tenant",
            code="EMAIL_EXISTS",
        )

    # Validate role and factories belong to this tenant
    _validate_role_tenant(session, user_in.role_id, tenant_id)
    _validate_factories_tenant(session, user_in.factory_ids, tenant_id)

    # Create user
    user = User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password),
        tenant_id=tenant_id,
        role_id=user_in.role_id,
        is_active=True,
        is_superuser=False,
    )
    session.add(user)
    session.flush()

    # Assign factories
    _set_user_factories(session, user, user_in.factory_ids)

    session.commit()
    session.refresh(user)
    return user


def update_user_by_admin(
    *,
    session: Session,
    user: User,
    user_in: UserUpdateByAdmin,
    tenant_id: uuid.UUID,
) -> User:
    """
    Update a user as an admin.
    Validates role and factories belong to the same tenant if changed.
    """
    if user_in.role_id is not None:
        _validate_role_tenant(session, user_in.role_id, tenant_id)
        user.role_id = user_in.role_id

    if user_in.factory_ids is not None:
        _validate_factories_tenant(session, user_in.factory_ids, tenant_id)
        _set_user_factories(session, user, user_in.factory_ids)

    if user_in.full_name is not None:
        user.full_name = user_in.full_name

    if user_in.is_active is not None:
        user.is_active = user_in.is_active

    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def deactivate_user(*, session: Session, user: User) -> User:
    """Soft-delete: set is_active = False."""
    user.is_active = False
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def get_users_by_tenant(
    *,
    session: Session,
    tenant_id: uuid.UUID,
    page: int = 1,
    limit: int = 20,
    factory_id: uuid.UUID | None = None,
) -> tuple[list[User], int]:
    """
    Return paginated users for a tenant.
    Optionally filter by factory_id (for future supervisor use in Story 1.6).
    Returns (users, total_count).
    """
    base = select(User).where(User.tenant_id == tenant_id)

    if factory_id is not None:
        from app.modules.factories.association import UserFactory

        base = base.join(UserFactory, UserFactory.user_id == User.id).where(
            UserFactory.factory_id == factory_id
        )

    # Total count
    count_stmt = select(func.count()).select_from(base.subquery())
    total = session.exec(count_stmt).one()

    # Paginated results
    offset = (page - 1) * limit
    stmt = base.order_by(col(User.created_at).desc()).offset(offset).limit(limit)
    users = list(session.exec(stmt).all())

    return users, total
