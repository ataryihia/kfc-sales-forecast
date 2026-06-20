from datetime import date

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.forecast import ForecastItem, ForecastRun


def get_forecast_run(db: Session, target_date: date) -> ForecastRun | None:
    return db.scalar(select(ForecastRun).where(ForecastRun.target_date == target_date))


def delete_forecast_items_for_date(db: Session, target_date: date) -> None:
    db.execute(delete(ForecastItem).where(ForecastItem.forecast_date == target_date))


def list_forecast_dates(db: Session) -> list[date]:
    return list(
        db.scalars(
            select(ForecastRun.target_date)
            .where(ForecastRun.status == "completed")
            .order_by(ForecastRun.target_date)
        )
    )


def get_completed_forecast_run(db: Session, target_date: date) -> ForecastRun | None:
    return db.scalar(
        select(ForecastRun).where(
            ForecastRun.target_date == target_date,
            ForecastRun.status == "completed",
        )
    )


def list_forecast_items_for_store_date(
    db: Session,
    store_external_code: str,
    target_date: date,
) -> list[ForecastItem]:
    return list(
        db.scalars(
            select(ForecastItem)
            .where(
                ForecastItem.store_external_code == store_external_code,
                ForecastItem.forecast_date == target_date,
            )
            .order_by(ForecastItem.hour, ForecastItem.product_name)
        )
    )
