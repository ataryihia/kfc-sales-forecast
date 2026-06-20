from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import Product, Store, StoreProduct


def list_stores(db: Session) -> list[Store]:
    return list(db.scalars(select(Store).order_by(Store.name)))


def get_store(db: Session, store_id: int) -> Store | None:
    return db.get(Store, store_id)


def list_store_products(db: Session, store_id: int) -> list[Product]:
    return list(
        db.scalars(
            select(Product)
            .join(StoreProduct, StoreProduct.product_id == Product.id)
            .where(StoreProduct.store_id == store_id, StoreProduct.is_active.is_(True))
            .order_by(Product.name)
        )
    )


def list_active_store_products(db: Session) -> list[tuple[StoreProduct, Store, Product]]:
    return list(
        db.execute(
            select(StoreProduct, Store, Product)
            .join(Store, Store.id == StoreProduct.store_id)
            .join(Product, Product.id == StoreProduct.product_id)
            .where(StoreProduct.is_active.is_(True))
            .order_by(Store.name, Product.name)
        )
    )
