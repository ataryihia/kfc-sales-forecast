from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.sale import Sale, SaleItem


def list_sale_items_for_local_date_range(
    db: Session,
    from_date: date,
    to_date: date,
    timezone: ZoneInfo,
) -> list[tuple[str, str, datetime, int]]:
    start_at = datetime.combine(from_date, time.min, tzinfo=timezone).astimezone(UTC)
    end_at = datetime.combine(to_date + timedelta(days=1), time.min, tzinfo=timezone).astimezone(UTC)
    return list(
        db.execute(
            select(Sale.store_external_code, SaleItem.product_sku, Sale.sold_at, SaleItem.quantity)
            .join(SaleItem, SaleItem.sale_id == Sale.id)
            .where(Sale.sold_at >= start_at, Sale.sold_at < end_at)
        )
    )
