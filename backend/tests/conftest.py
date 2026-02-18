import uuid
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, delete

from app.core.config import settings
from app.core.db import engine, init_db
from app.main import app
from app.models import Item, User, Tenant
from app.modules.roles.models import Role, RolePermission
from app.modules.roles.schemas import PermissionUpdate, RoleCreate
from app.modules.roles.service import assign_role_to_user, create_role
from app.modules.factories.models import Factory, UserFactory
from app.modules.factories.schemas import FactoryCreate
from app.modules.factories.service import assign_factories_to_user, create_factory
from app.services.audit import AuditLog
from tests.utils.user import authentication_token_from_email
from tests.utils.utils import get_superuser_token_headers


@pytest.fixture(scope="session", autouse=True)
def db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        init_db(session)
        yield session
        # Clean up in reverse dependency order
        statement = delete(AuditLog)
        session.execute(statement)
        statement = delete(Item)
        session.execute(statement)
        statement = delete(UserFactory)
        session.execute(statement)
        statement = delete(User)
        session.execute(statement)
        statement = delete(Factory)
        session.execute(statement)
        statement = delete(RolePermission)
        session.execute(statement)
        statement = delete(Role)
        session.execute(statement)
        # Note: We don't delete Tenant as it's a root entity
        # and other tests may depend on the default tenant
        session.commit()


@pytest.fixture(scope="module")
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def superuser_token_headers(client: TestClient) -> dict[str, str]:
    return get_superuser_token_headers(client)


@pytest.fixture(scope="module")
def normal_user_token_headers(client: TestClient, db: Session) -> dict[str, str]:
    return authentication_token_from_email(
        client=client, email=settings.EMAIL_TEST_USER, db=db
    )


@pytest.fixture(scope="module")
def test_role(db: Session) -> Role:
    """A test role with dashboard and alerts permissions."""
    from app.modules.tenants.service import get_or_create_default_tenant

    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)
    role = create_role(
        session=db,
        role_create=RoleCreate(
            name=f"Test Role {unique}",
            description="Role for fixture-based testing",
            is_default=False,
            permissions=[
                PermissionUpdate(module_name="dashboard", has_access=True),
                PermissionUpdate(module_name="alerts", has_access=True),
            ],
        ),
        tenant_id=tenant.id,
    )
    return role


@pytest.fixture(scope="module")
def test_user_with_role(db: Session, test_role: Role) -> User:
    """A user assigned to test_role."""
    from app.modules.tenants.service import get_or_create_default_tenant
    from app.modules.users.schemas import UserCreate
    from app.modules.users.service import create_user

    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"role_user_{unique}@example.com",
            password="Test1234!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    assign_role_to_user(session=db, user_id=user.id, role_id=test_role.id)
    db.refresh(user)
    return user


@pytest.fixture(scope="module")
def authenticated_user_with_role_headers(
    client: TestClient, db: Session, test_user_with_role: User
) -> dict[str, str]:
    """Auth headers for a user that has the test_role assigned."""
    return authentication_token_from_email(
        client=client, email=test_user_with_role.email, db=db
    )


@pytest.fixture(scope="module")
def test_factory(db: Session) -> Factory:
    """A test factory in the default tenant."""
    from app.modules.tenants.service import get_or_create_default_tenant

    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)
    factory = create_factory(
        session=db,
        factory_create=FactoryCreate(
            name=f"Test Factory {unique}",
            status="ACTIVE",
        ),
        tenant_id=tenant.id,
    )
    return factory


@pytest.fixture(scope="module")
def test_user_with_factory(db: Session, test_factory: Factory) -> User:
    """A user assigned to the test_factory."""
    from app.modules.tenants.service import get_or_create_default_tenant
    from app.modules.users.schemas import UserCreate
    from app.modules.users.service import create_user

    unique = uuid.uuid4().hex[:8]
    tenant = get_or_create_default_tenant(session=db)
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"factory_user_{unique}@example.com",
            password="Test1234!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    assign_factories_to_user(
        session=db,
        user_id=user.id,
        factory_ids=[test_factory.id],
        tenant_id=tenant.id,
    )
    db.refresh(user)
    return user


@pytest.fixture(scope="module")
def factory_scoped_user_headers(
    client: TestClient, db: Session, test_user_with_factory: User
) -> dict[str, str]:
    """Auth headers for a user assigned to test_factory."""
    return authentication_token_from_email(
        client=client, email=test_user_with_factory.email, db=db
    )


# ---------------------------------------------------------------------------
# Admin User Management Fixtures (Story 1.5)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def admin_role(db: Session) -> Role:
    """The seeded Admin role in the default tenant."""
    from app.modules.tenants.service import get_or_create_default_tenant
    from sqlmodel import select

    tenant = get_or_create_default_tenant(session=db)
    role = db.exec(
        select(Role)
        .where(Role.tenant_id == tenant.id)
        .where(Role.name == "Admin")
    ).first()
    assert role is not None, "Admin role must exist (seeded)"
    return role


@pytest.fixture(scope="module")
def test_admin_user(db: Session, admin_role: Role, test_factory: Factory) -> User:
    """A user with Admin role and a factory assignment."""
    from app.modules.users.schemas import UserCreate
    from app.modules.users.service import create_user

    unique = uuid.uuid4().hex[:8]
    from app.modules.tenants.service import get_or_create_default_tenant

    tenant = get_or_create_default_tenant(session=db)
    user = create_user(
        session=db,
        user_create=UserCreate(
            email=f"admin_{unique}@example.com",
            password="Admin1234!",
            is_active=True,
            is_superuser=False,
        ),
        tenant_id=tenant.id,
    )
    assign_role_to_user(session=db, user_id=user.id, role_id=admin_role.id)
    assign_factories_to_user(
        session=db,
        user_id=user.id,
        factory_ids=[test_factory.id],
        tenant_id=tenant.id,
    )
    db.refresh(user)
    return user


@pytest.fixture(scope="module")
def test_admin_headers(
    client: TestClient, db: Session, test_admin_user: User
) -> dict[str, str]:
    """Auth headers for a user with Admin role."""
    return authentication_token_from_email(
        client=client, email=test_admin_user.email, db=db
    )
