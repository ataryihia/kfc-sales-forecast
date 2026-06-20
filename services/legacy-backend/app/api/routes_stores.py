from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.store_repository import list_stores
from app.schemas.stores import StoreRead

router = APIRouter(prefix="/stores", tags=["stores"])


@router.get("", response_model=list[StoreRead])
def get_stores(db: Session = Depends(get_db)) -> list[StoreRead]:
    return list_stores(db)
