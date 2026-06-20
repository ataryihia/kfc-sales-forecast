from collections import defaultdict
from datetime import UTC, date
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.repositories.sales_repository import list_sale_items_for_local_date_range
from app.schemas.sales import HourlySalesTotalRead


def get_hourly_totals(
    db: Session,
    from_date: date,
    to_date: date,
    timezone_name: str,
) -> list[HourlySalesTotalRead]:
    timezone = ZoneInfo(timezone_name)
    totals: dict[tuple[str, str, date, int], int] = defaultdict(int)

    for store_external_code, product_sku, sold_at, quantity in list_sale_items_for_local_date_range(
        db, from_date, to_date, timezone
    ):
        if sold_at.tzinfo is None:
            sold_at = sold_at.replace(tzinfo=UTC)
        local_sold_at = sold_at.astimezone(timezone)
        totals[(store_external_code, product_sku, local_sold_at.date(), local_sold_at.hour)] += quantity

    return [
        HourlySalesTotalRead(
            store_external_code=store_external_code,
            product_sku=product_sku,
            local_date=local_date,
            hour=hour,
            total_quantity=total_quantity,
        )
        for (store_external_code, product_sku, local_date, hour), total_quantity in sorted(totals.items())
    ]
