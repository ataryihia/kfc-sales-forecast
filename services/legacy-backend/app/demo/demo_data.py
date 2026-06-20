from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.demo.sales_generator import seed_demo_historical_sales
from app.models.sale import Sale
from app.seed.reference_data import seed_reference_data


def seed_demo_data(db: Session) -> None:
    stores, products = seed_reference_data(db)
    if _demo_sales_exist(db):
        return
    seed_demo_historical_sales(db, stores, products)


def _demo_sales_exist(db: Session) -> bool:
    return bool(db.scalar(select(func.count(Sale.id))))
