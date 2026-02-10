import uuid

from sqlmodel import Session, select

from app.core.security import get_password_hash, verify_password
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserUpdate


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
