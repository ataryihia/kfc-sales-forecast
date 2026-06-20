from datetime import date

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.forecast import ForecastItem, ForecastRun
from app.models.product import Product
from app.models.sale import Sale, SaleItem
from app.models.store import Store, StoreProduct


def get_forecast_run(db: Session, target_date: date) -> ForecastRun | None:
    return db.scalar(select(ForecastRun).where(ForecastRun.target_date == target_date))


def delete_forecast_items_for_date(db: Session, target_date: date) -> None:
    db.execute(delete(ForecastItem).where(ForecastItem.forecast_date == target_date))


def list_active_store_products(db: Session) -> list[StoreProduct]:
    return list(
        db.scalars(
            select(StoreProduct)
            .where(StoreProduct.is_active.is_(True))
            .order_by(StoreProduct.store_id, StoreProduct.product_id)
        )
    )


def list_sales_items_in_range(db: Session, start_at, end_at) -> list[tuple[int, int, object, int]]:
    return list(
        db.execute(
            select(Sale.store_id, SaleItem.product_id, Sale.sold_at, SaleItem.quantity)
            .join(SaleItem, SaleItem.sale_id == Sale.id)
            .where(Sale.sold_at >= start_at, Sale.sold_at < end_at)
        )
    )


def list_forecast_dates(db: Session) -> list[date]:
    return list(
        db.scalars(
            select(ForecastRun.target_date)
            .where(ForecastRun.status == "completed")
            .order_by(ForecastRun.target_date)
        )
    )


def get_store(db: Session, store_id: int) -> Store | None:
    return db.get(Store, store_id)


def get_completed_forecast_run(db: Session, target_date: date) -> ForecastRun | None:
    return db.scalar(
        select(ForecastRun).where(
            ForecastRun.target_date == target_date,
            ForecastRun.status == "completed",
        )
    )


def list_forecast_items_for_store_date(db: Session, store_id: int, target_date: date) -> list[ForecastItem]:
    return list(
        db.scalars(
            select(ForecastItem)
            .join(Product, Product.id == ForecastItem.product_id)
            .where(
                ForecastItem.store_id == store_id,
                ForecastItem.forecast_date == target_date,
            )
            .order_by(ForecastItem.hour, Product.name)
        )
    )
