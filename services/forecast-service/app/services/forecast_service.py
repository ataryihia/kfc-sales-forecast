from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.clients.catalog_client import get_active_store_products
from app.clients.sales_client import get_hourly_totals
from app.core.config import get_app_config
from app.models.forecast import ForecastItem, ForecastRun
from app.repositories.forecast_repository import delete_forecast_items_for_date, get_forecast_run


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

        forecast_items = _build_forecast_items(db, run, resolved_target_date)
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


def _build_forecast_items(db: Session, run: ForecastRun, target_date: date) -> list[ForecastItem]:
    forecast_config = get_app_config().forecast
    window_start_date = target_date - timedelta(days=forecast_config.history_window_days)
    window_end_date = target_date - timedelta(days=1)
    business_hours = range(forecast_config.business_hours.start, forecast_config.business_hours.end + 1)

    active_store_products = get_active_store_products()
    hourly_totals = defaultdict(int)
    for total in get_hourly_totals(window_start_date, window_end_date):
        if total.hour not in business_hours:
            continue
        hourly_totals[(total.store_external_code, total.product_sku, total.local_date, total.hour)] += (
            total.total_quantity
        )

    forecast_items: list[ForecastItem] = []
    for store_product in active_store_products:
        for hour in business_hours:
            total_for_window = sum(
                hourly_totals[
                    (
                        store_product.store_external_code,
                        store_product.product_sku,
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
                    store_external_code=store_product.store_external_code,
                    store_name=store_product.store_name,
                    product_sku=store_product.product_sku,
                    product_name=store_product.product_name,
                    forecast_date=target_date,
                    hour=hour,
                    predicted_quantity=Decimal(predicted_quantity),
                )
            )

    return forecast_items
