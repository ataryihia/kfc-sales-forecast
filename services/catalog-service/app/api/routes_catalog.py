from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.catalog_repository import (
    get_store,
    list_active_store_products,
    list_store_products,
    list_stores,
)
from app.schemas.catalog import ActiveStoreProductRead, ProductRead, StoreRead

router = APIRouter(tags=["catalog"])


@router.get("/stores", response_model=list[StoreRead])
def get_stores(db: Session = Depends(get_db)) -> list[StoreRead]:
    return list_stores(db)


@router.get("/stores/{store_id}", response_model=StoreRead)
def get_store_by_id(store_id: int, db: Session = Depends(get_db)) -> StoreRead:
    store = get_store(db, store_id)
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")
    return StoreRead.model_validate(store)


@router.get("/stores/{store_id}/products", response_model=list[ProductRead])
def get_products_for_store(store_id: int, db: Session = Depends(get_db)) -> list[ProductRead]:
    store = get_store(db, store_id)
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")
    return list_store_products(db, store_id)


@router.get("/active-store-products", response_model=list[ActiveStoreProductRead])
def get_active_store_products(db: Session = Depends(get_db)) -> list[ActiveStoreProductRead]:
    return [
        ActiveStoreProductRead(
            store_id=store.id,
            store_name=store.name,
            store_external_code=store.external_code,
            product_id=product.id,
            product_name=product.name,
            product_sku=product.sku,
        )
        for _, store, product in list_active_store_products(db)
    ]
