from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.config import get_app_config
from app.models.forecast import ForecastItem, ForecastRun
from app.repositories.forecast_repository import (
    delete_forecast_items_for_date,
    get_forecast_run,
    list_active_store_products,
    list_sales_items_in_range,
)


@dataclass(frozen=True)
class ForecastGenerationResult:
    target_date: date
    status: str
    items_created: int


def generate_forecast(db: Session, target_date: date | None = None) -> ForecastGenerationResult:
    app_config = get_app_config()
    forecast_config = app_config.forecast
    timezone = ZoneInfo(forecast_config.timezone)
    resolved_target_date = target_date or (datetime.now(timezone).date() + timedelta(days=1))
    generated_at = datetime.now(UTC)

    try:
        run = _get_or_create_run(db, resolved_target_date)
        run.status = "running"
        run.generated_at = generated_at
        run.history_window_days = forecast_config.history_window_days
        db.flush()

        delete_forecast_items_for_date(db, resolved_target_date)

        forecast_items = _build_forecast_items(db, run, resolved_target_date, timezone)
        db.add_all(forecast_items)

        run.status = "completed"
        run.generated_at = generated_at
        db.commit()
        return ForecastGenerationResult(
            target_date=resolved_target_date,
            status=run.status,
            items_created=len(forecast_items),
        )
    except Exception:
        db.rollback()
        _mark_run_failed(db, resolved_target_date, forecast_config.history_window_days)
        raise


def _get_or_create_run(db: Session, target_date: date) -> ForecastRun:
    run = get_forecast_run(db, target_date)
    if run is not None:
        return run

    run = ForecastRun(
        target_date=target_date,
        generated_at=datetime.now(UTC),
        history_window_days=get_app_config().forecast.history_window_days,
        status="running",
    )
    db.add(run)
    return run


def _mark_run_failed(db: Session, target_date: date, history_window_days: int) -> None:
    try:
        run = get_forecast_run(db, target_date)
        if run is None:
            run = ForecastRun(
                target_date=target_date,
                generated_at=datetime.now(UTC),
                history_window_days=history_window_days,
                status="failed",
            )
            db.add(run)
        else:
            run.status = "failed"
            run.generated_at = datetime.now(UTC)
            run.history_window_days = history_window_days
        db.commit()
    except Exception:
        db.rollback()


def _build_forecast_items(
    db: Session,
    run: ForecastRun,
    target_date: date,
    timezone: ZoneInfo,
) -> list[ForecastItem]:
    forecast_config = get_app_config().forecast
    window_start_date = target_date - timedelta(days=forecast_config.history_window_days)
    window_end_date = target_date
    start_at = datetime.combine(window_start_date, time.min, tzinfo=timezone).astimezone(UTC)
    end_at = datetime.combine(window_end_date, time.min, tzinfo=timezone).astimezone(UTC)
    business_hours = range(forecast_config.business_hours.start, forecast_config.business_hours.end + 1)

    hourly_totals: dict[tuple[int, int, date, int], int] = defaultdict(int)
    for store_id, product_id, sold_at, quantity in list_sales_items_in_range(db, start_at, end_at):
        local_sold_at = sold_at.astimezone(timezone)
        local_date = local_sold_at.date()
        local_hour = local_sold_at.hour
        if local_hour not in business_hours:
            continue
        hourly_totals[(store_id, product_id, local_date, local_hour)] += quantity

    forecast_items: list[ForecastItem] = []
    for store_product in list_active_store_products(db):
        for hour in business_hours:
            total_for_window = sum(
                hourly_totals[
                    (
                        store_product.store_id,
                        store_product.product_id,
                        window_start_date + timedelta(days=day_offset),
                        hour,
                    )
                ]
                for day_offset in range(forecast_config.history_window_days)
            )
            predicted_quantity = int((total_for_window / forecast_config.history_window_days) + 0.5)
            forecast_items.append(
                ForecastItem(
                    forecast_run_id=run.id,
                    store_id=store_product.store_id,
                    product_id=store_product.product_id,
                    forecast_date=target_date,
                    hour=hour,
                    predicted_quantity=Decimal(predicted_quantity),
                )
            )

    return forecast_items
