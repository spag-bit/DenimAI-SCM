import uuid

from sqlmodel import Session, select

from app.modules.tenants.models import Tenant
from app.modules.tenants.schemas import TenantCreate


# Default tenant constants
DEFAULT_TENANT_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")
DEFAULT_TENANT_NAME = "Default"
DEFAULT_TENANT_SLUG = "default"


def get_tenant_by_id(*, session: Session, tenant_id: uuid.UUID) -> Tenant | None:
    """Get a tenant by its ID."""
    return session.get(Tenant, tenant_id)


def get_tenant_by_slug(*, session: Session, slug: str) -> Tenant | None:
    """Get a tenant by its unique slug."""
    statement = select(Tenant).where(Tenant.slug == slug)
    return session.exec(statement).first()


def create_tenant(*, session: Session, tenant_create: TenantCreate) -> Tenant:
    """Create a new tenant."""
    db_tenant = Tenant.model_validate(tenant_create)
    session.add(db_tenant)
    session.commit()
    session.refresh(db_tenant)
    return db_tenant


def get_or_create_default_tenant(*, session: Session) -> Tenant:
    """Get the default tenant, creating it if it doesn't exist."""
    tenant = get_tenant_by_id(session=session, tenant_id=DEFAULT_TENANT_ID)
    if tenant:
        return tenant

    # Create default tenant with specific ID
    default_tenant = Tenant(
        id=DEFAULT_TENANT_ID,
        name=DEFAULT_TENANT_NAME,
        slug=DEFAULT_TENANT_SLUG,
        is_active=True,
    )
    session.add(default_tenant)
    session.commit()
    session.refresh(default_tenant)
    return default_tenant
