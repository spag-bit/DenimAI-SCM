import uuid
from typing import Sequence

from sqlmodel import Session, select

from app.core.exceptions import AppHTTPException
from app.modules.factories.models import Factory, UserFactory
from app.modules.factories.schemas import FactoryCreate, FactoryUpdate

VALID_FACTORY_STATUSES = frozenset({"ACTIVE", "MAINTENANCE", "INACTIVE"})

DEFAULT_FACTORY_NAME = "Main Factory"


def create_factory(
    *, session: Session, factory_create: FactoryCreate, tenant_id: uuid.UUID
) -> Factory:
    """Create a new factory for a tenant."""
    if factory_create.status not in VALID_FACTORY_STATUSES:
        raise AppHTTPException(
            status_code=400,
            detail=f"Invalid factory status. Must be one of: {', '.join(sorted(VALID_FACTORY_STATUSES))}",
            code="INVALID_FACTORY_STATUS",
        )

    # Check uniqueness within tenant
    existing = session.exec(
        select(Factory)
        .where(Factory.tenant_id == tenant_id)
        .where(Factory.name == factory_create.name)
    ).first()
    if existing:
        raise AppHTTPException(
            status_code=400,
            detail="A factory with this name already exists in your organization",
            code="FACTORY_NAME_EXISTS",
        )

    db_factory = Factory(
        tenant_id=tenant_id,
        name=factory_create.name,
        status=factory_create.status,
    )
    session.add(db_factory)
    session.commit()
    session.refresh(db_factory)
    return db_factory


def get_factory_by_id(
    *, session: Session, factory_id: uuid.UUID
) -> Factory | None:
    """Get a factory by its primary key."""
    return session.get(Factory, factory_id)


def get_factories_by_tenant(
    *, session: Session, tenant_id: uuid.UUID
) -> Sequence[Factory]:
    """Get all factories for a specific tenant."""
    statement = (
        select(Factory)
        .where(Factory.tenant_id == tenant_id)
        .order_by(Factory.name)
    )
    return session.exec(statement).all()


def update_factory(
    *, session: Session, db_factory: Factory, factory_in: FactoryUpdate
) -> Factory:
    """Update factory name and/or status."""
    if factory_in.status is not None and factory_in.status not in VALID_FACTORY_STATUSES:
        raise AppHTTPException(
            status_code=400,
            detail=f"Invalid factory status. Must be one of: {', '.join(sorted(VALID_FACTORY_STATUSES))}",
            code="INVALID_FACTORY_STATUS",
        )

    # Check name uniqueness within tenant if name is being updated
    if factory_in.name is not None and factory_in.name != db_factory.name:
        existing = session.exec(
            select(Factory)
            .where(Factory.tenant_id == db_factory.tenant_id)
            .where(Factory.name == factory_in.name)
        ).first()
        if existing:
            raise AppHTTPException(
                status_code=400,
                detail="A factory with this name already exists in your organization",
                code="FACTORY_NAME_EXISTS",
            )

    factory_data = factory_in.model_dump(exclude_unset=True)
    db_factory.sqlmodel_update(factory_data)
    session.add(db_factory)
    session.commit()
    session.refresh(db_factory)
    return db_factory


def delete_factory(*, session: Session, db_factory: Factory) -> None:
    """
    Hard-delete a factory from the database.
    Prevents deletion if users are currently assigned to this factory.
    """
    # Check for assigned users
    assigned = session.exec(
        select(UserFactory).where(UserFactory.factory_id == db_factory.id)
    ).first()
    if assigned:
        raise AppHTTPException(
            status_code=400,
            detail="Cannot delete factory with assigned users. Remove all user assignments first.",
            code="FACTORY_HAS_USERS",
        )

    session.delete(db_factory)
    session.commit()


def assign_factories_to_user(
    *,
    session: Session,
    user_id: uuid.UUID,
    factory_ids: list[uuid.UUID],
    tenant_id: uuid.UUID,
) -> list[uuid.UUID]:
    """
    Assign a set of factories to a user (replaces existing assignments).
    Validates all factories belong to the same tenant.

    Returns the list of assigned factory IDs.
    """
    from app.modules.users.models import User

    user = session.get(User, user_id)
    if not user:
        raise AppHTTPException(
            status_code=404,
            detail="User not found",
            code="USER_NOT_FOUND",
        )

    # Validate user is in the same tenant
    if user.tenant_id != tenant_id:
        raise AppHTTPException(
            status_code=403,
            detail="Cannot manage factories for a user in a different tenant",
            code="CROSS_TENANT_ACCESS",
        )

    # Validate all factories exist and belong to the same tenant (batch query)
    if factory_ids:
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
                    detail=f"Factory {f.id} belongs to a different tenant",
                    code="CROSS_TENANT_FACTORY_ASSIGNMENT",
                )

    # Remove existing assignments for this user
    existing = session.exec(
        select(UserFactory).where(UserFactory.user_id == user_id)
    ).all()
    for uf in existing:
        session.delete(uf)
    session.flush()

    # Create new assignments
    for fid in factory_ids:
        uf = UserFactory(user_id=user_id, factory_id=fid)
        session.add(uf)

    session.commit()
    session.refresh(user)
    return [f.id for f in user.factories]


def seed_default_factory(*, session: Session, tenant_id: uuid.UUID) -> Factory:
    """
    Seed the default 'Main Factory' for a tenant (idempotent).
    Safe to call multiple times.
    """
    existing = session.exec(
        select(Factory)
        .where(Factory.tenant_id == tenant_id)
        .where(Factory.name == DEFAULT_FACTORY_NAME)
    ).first()

    if existing:
        return existing

    factory = Factory(
        tenant_id=tenant_id,
        name=DEFAULT_FACTORY_NAME,
        status="ACTIVE",
    )
    session.add(factory)
    session.commit()
    session.refresh(factory)
    return factory
