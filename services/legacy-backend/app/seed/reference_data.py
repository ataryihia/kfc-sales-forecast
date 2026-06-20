from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.store import Store, StoreProduct


STORES = [
    {"name": "KFC Hadera", "external_code": "HDR-001"},
    {"name": "KFC Netanya", "external_code": "NTY-001"},
    {"name": "KFC Tel Aviv", "external_code": "TLV-001"},
]

PRODUCTS = [
    {"name": "Zinger Burger", "sku": "ZINGER-BURGER"},
    {"name": "Hot Wings", "sku": "HOT-WINGS"},
    {"name": "Fries", "sku": "FRIES"},
    {"name": "Chicken Bucket", "sku": "CHICKEN-BUCKET"},
    {"name": "Coleslaw", "sku": "COLESLAW"},
    {"name": "Pepsi", "sku": "PEPSI"},
]


def seed_reference_data(db: Session) -> tuple[list[Store], list[Product]]:
    stores = [_get_or_create_store(db, store_data) for store_data in STORES]
    products = [_get_or_create_product(db, product_data) for product_data in PRODUCTS]
    db.flush()

    for store in stores:
        for product in products:
            _get_or_create_store_product(db, store, product)

    db.commit()
    return stores, products


def _get_or_create_store(db: Session, store_data: dict[str, str]) -> Store:
    store = db.scalar(select(Store).where(Store.external_code == store_data["external_code"]))
    if store is not None:
        return store
    store = Store(**store_data)
    db.add(store)
    return store


def _get_or_create_product(db: Session, product_data: dict[str, str]) -> Product:
    product = db.scalar(select(Product).where(Product.sku == product_data["sku"]))
    if product is not None:
        return product
    product = Product(**product_data)
    db.add(product)
    return product


def _get_or_create_store_product(db: Session, store: Store, product: Product) -> StoreProduct:
    store_product = db.scalar(
        select(StoreProduct).where(
            StoreProduct.store_id == store.id,
            StoreProduct.product_id == product.id,
        )
    )
    if store_product is not None:
        return store_product
    store_product = StoreProduct(store_id=store.id, product_id=product.id)
    db.add(store_product)
    return store_product
