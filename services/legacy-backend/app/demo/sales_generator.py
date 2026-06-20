import random
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.config import get_app_config
from app.models.product import Product
from app.models.sale import Sale, SaleItem
from app.models.store import Store


STORE_DEMAND_MULTIPLIER = {
    "HDR-001": 0.8,
    "NTY-001": 1.0,
    "TLV-001": 1.35,
}

PRODUCT_WEIGHTS = {
    "ZINGER-BURGER": 28,
    "HOT-WINGS": 22,
    "FRIES": 24,
    "CHICKEN-BUCKET": 10,
    "COLESLAW": 8,
    "PEPSI": 26,
}


def seed_demo_historical_sales(db: Session, stores: list[Store], products: list[Product]) -> None:
    app_config = get_app_config()
    business_hours = app_config.forecast.business_hours
    timezone = ZoneInfo(app_config.forecast.timezone)
    today = datetime.now(timezone).date()
    rng = random.Random(20260619)
    product_by_sku = {product.sku: product for product in products}

    for offset in range(app_config.demo.historical_sales_days, 0, -1):
        business_date = today - timedelta(days=offset)
        is_weekend = business_date.weekday() in (4, 5)

        for store in stores:
            store_multiplier = STORE_DEMAND_MULTIPLIER.get(store.external_code or "", 1.0)
            for hour in range(business_hours.start, business_hours.end + 1):
                orders_count = _orders_for_hour(rng, hour, store_multiplier, is_weekend)
                for order_index in range(orders_count):
                    sold_at = _random_sold_at(rng, business_date, hour, timezone)
                    sale = Sale(store_id=store.id, sold_at=sold_at)
                    sale.items = _build_sale_items(rng, product_by_sku, hour, is_weekend, order_index)
                    db.add(sale)

    db.commit()


def _orders_for_hour(rng: random.Random, hour: int, store_multiplier: float, is_weekend: bool) -> int:
    if 12 <= hour <= 14:
        base_orders = 8
    elif 18 <= hour <= 21:
        base_orders = 10
    elif 15 <= hour <= 17:
        base_orders = 5
    elif 8 <= hour <= 10:
        base_orders = 2
    else:
        base_orders = 3

    weekend_multiplier = 1.25 if is_weekend else 1.0
    expected_orders = base_orders * store_multiplier * weekend_multiplier
    lower_bound = max(0, int(expected_orders * 0.65))
    upper_bound = max(lower_bound, int(expected_orders * 1.35))
    return rng.randint(lower_bound, upper_bound)


def _random_sold_at(rng: random.Random, business_date: date, hour: int, timezone: ZoneInfo) -> datetime:
    local_sold_at = datetime.combine(
        business_date,
        time(hour=hour, minute=rng.randint(0, 59), second=rng.randint(0, 59)),
        tzinfo=timezone,
    )
    return local_sold_at.astimezone(UTC)


def _build_sale_items(
    rng: random.Random,
    product_by_sku: dict[str, Product],
    hour: int,
    is_weekend: bool,
    order_index: int,
) -> list[SaleItem]:
    item_count = rng.choices([1, 2, 3, 4], weights=[18, 45, 27, 10], k=1)[0]
    product_skus = list(PRODUCT_WEIGHTS)
    product_weights = [PRODUCT_WEIGHTS[sku] for sku in product_skus]

    selected_skus: set[str] = set()
    while len(selected_skus) < item_count:
        selected_skus.add(rng.choices(product_skus, weights=product_weights, k=1)[0])

    if order_index % 3 == 0:
        selected_skus.add("FRIES")
    if hour >= 11 and "PEPSI" not in selected_skus and rng.random() < 0.55:
        selected_skus.add("PEPSI")

    return [
        SaleItem(product_id=product_by_sku[sku].id, quantity=_quantity_for_product(rng, sku, is_weekend))
        for sku in selected_skus
    ]


def _quantity_for_product(rng: random.Random, sku: str, is_weekend: bool) -> int:
    if sku == "CHICKEN-BUCKET":
        return rng.choices([1, 2], weights=[82, 18], k=1)[0]
    if sku in {"FRIES", "PEPSI"}:
        weights = [50, 35, 15] if is_weekend else [62, 28, 10]
        return rng.choices([1, 2, 3], weights=weights, k=1)[0]
    return rng.choices([1, 2], weights=[78, 22], k=1)[0]
