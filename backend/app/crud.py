import uuid

from sqlmodel import Session

from app.models import Item, ItemCreate
from app.modules.auth.service import authenticate
from app.modules.users.service import create_user, get_user_by_email, update_user

__all__ = [
    "create_user",
    "update_user",
    "get_user_by_email",
    "authenticate",
    "create_item",
]


def create_item(
    *, session: Session, item_in: ItemCreate, owner_id: uuid.UUID, tenant_id: uuid.UUID
) -> Item:
    """Create a new item with tenant assignment."""
    db_item = Item.model_validate(
        item_in, update={"owner_id": owner_id, "tenant_id": tenant_id}
    )
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item
