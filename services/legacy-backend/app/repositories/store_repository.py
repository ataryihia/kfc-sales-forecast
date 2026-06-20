from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.store import Store


def list_stores(db: Session) -> list[Store]:
    return list(db.scalars(select(Store).order_by(Store.name)))
