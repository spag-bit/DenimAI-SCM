from sqlmodel import Session, create_engine, select

from app.core.config import settings
from app.models import User, UserCreate
from app.modules.roles.models import Role
from app.modules.roles.service import seed_default_roles
from app.modules.tenants.service import get_or_create_default_tenant
from app.modules.users.service import create_user
from app.modules.factories.service import seed_default_factory
from app.modules.factories.models import UserFactory

engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))


# make sure all SQLModel models are imported (app.models) before initializing DB
# otherwise, SQLModel might fail to initialize relationships properly
# for more details: https://github.com/fastapi/full-stack-fastapi-template/issues/28


def init_db(session: Session) -> None:
    # Tables should be created with Alembic migrations
    # But if you don't want to use migrations, create
    # the tables un-commenting the next lines
    # from sqlmodel import SQLModel

    # This works because the models are already imported and registered from app.models
    # SQLModel.metadata.create_all(engine)

    # Create default tenant if it doesn't exist (multi-tenancy support)
    default_tenant = get_or_create_default_tenant(session=session)

    # Seed default roles for the default tenant (RBAC - Story 1.3)
    seed_default_roles(session=session, tenant_id=default_tenant.id)

    user = session.exec(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    ).first()
    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            is_superuser=True,
        )
        user = create_user(
            session=session, user_create=user_in, tenant_id=default_tenant.id
        )

    # Assign Admin role to superuser if not already assigned (idempotent)
    if not user.role_id:
        admin_role = session.exec(
            select(Role)
            .where(Role.tenant_id == default_tenant.id)
            .where(Role.name == "Admin")
        ).first()
        if admin_role:
            user.role_id = admin_role.id
            session.add(user)
            session.commit()

    # Seed default factory for the default tenant (Factory Hierarchy - Story 1.4)
    default_factory = seed_default_factory(session=session, tenant_id=default_tenant.id)

    # Assign superuser to default factory if not already assigned (idempotent)
    existing_assignment = session.exec(
        select(UserFactory)
        .where(UserFactory.user_id == user.id)
        .where(UserFactory.factory_id == default_factory.id)
    ).first()
    if not existing_assignment:
        uf = UserFactory(user_id=user.id, factory_id=default_factory.id)
        session.add(uf)
        session.commit()
