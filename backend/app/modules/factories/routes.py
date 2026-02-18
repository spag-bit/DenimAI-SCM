import uuid
from typing import Any

from fastapi import APIRouter, Depends

from app.api.deps import AdminOrSuperuser, CurrentTenantId, SessionDep
from app.core.exceptions import AppHTTPException
from app.modules.factories.schemas import (
    FactoriesPublic,
    FactoryCreate,
    FactoryPublic,
    FactoryUpdate,
)
from app.modules.factories.service import (
    create_factory,
    delete_factory,
    get_factories_by_tenant,
    get_factory_by_id,
    update_factory,
)

router = APIRouter(prefix="/factories", tags=["factories"])


@router.get("/", response_model=FactoriesPublic)
def list_factories(
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
) -> Any:
    """
    List all factories for the current tenant.
    Admin or superuser only (AC 3).
    """
    factories = get_factories_by_tenant(session=session, tenant_id=current_tenant_id)
    return FactoriesPublic(data=list(factories), count=len(factories))


@router.post("/", response_model=FactoryPublic, status_code=201)
def create_factory_endpoint(
    *,
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    factory_in: FactoryCreate,
) -> Any:
    """
    Create a new factory for the current tenant.
    Admin or superuser only (AC 6).
    """
    factory = create_factory(
        session=session,
        factory_create=factory_in,
        tenant_id=current_tenant_id,
    )
    return factory


@router.put("/{factory_id}", response_model=FactoryPublic)
def update_factory_endpoint(
    *,
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    factory_id: uuid.UUID,
    factory_in: FactoryUpdate,
) -> Any:
    """
    Update factory name or status.
    Admin or superuser only (AC 6).
    """
    db_factory = get_factory_by_id(session=session, factory_id=factory_id)
    if not db_factory or db_factory.tenant_id != current_tenant_id:
        raise AppHTTPException(
            status_code=404,
            detail="Factory not found",
            code="FACTORY_NOT_FOUND",
        )

    factory = update_factory(session=session, db_factory=db_factory, factory_in=factory_in)
    return factory


@router.delete("/{factory_id}", status_code=204)
def delete_factory_endpoint(
    *,
    session: SessionDep,
    current_user: AdminOrSuperuser,
    current_tenant_id: CurrentTenantId,
    factory_id: uuid.UUID,
) -> None:
    """
    Delete a factory (admin only).
    Returns 400 if users are assigned to this factory (AC 6).
    """
    db_factory = get_factory_by_id(session=session, factory_id=factory_id)
    if not db_factory or db_factory.tenant_id != current_tenant_id:
        raise AppHTTPException(
            status_code=404,
            detail="Factory not found",
            code="FACTORY_NOT_FOUND",
        )

    delete_factory(session=session, db_factory=db_factory)
