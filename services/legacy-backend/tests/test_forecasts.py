from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_app_config
from app.main import app
from app.models.forecast import ForecastItem
from app.models.store import StoreProduct
from app.services.forecast_service import generate_forecast


def _expected_forecast_item_count(db: Session) -> int:
    business_hours = get_app_config().forecast.business_hours
    active_store_products = db.scalar(
        select(func.count(StoreProduct.id)).where(StoreProduct.is_active.is_(True))
    )
    hours_count = business_hours.end - business_hours.start + 1
    return active_store_products * hours_count


def _forecast_item_count(db: Session, target_date: date) -> int:
    return db.scalar(select(func.count(ForecastItem.id)).where(ForecastItem.forecast_date == target_date))


def test_forecast_generation_creates_expected_number_of_items(db_session: Session) -> None:
    target_date = date(2027, 1, 15)

    result = generate_forecast(db_session, target_date)

    assert result.status == "completed"
    assert result.items_created == _expected_forecast_item_count(db_session)
    assert _forecast_item_count(db_session, target_date) == result.items_created


def test_forecast_regeneration_is_idempotent(db_session: Session) -> None:
    target_date = date(2027, 1, 16)

    first_result = generate_forecast(db_session, target_date)
    second_result = generate_forecast(db_session, target_date)

    assert first_result.items_created == second_result.items_created
    assert _forecast_item_count(db_session, target_date) == second_result.items_created


def test_get_stores_returns_seeded_stores() -> None:
    client = TestClient(app)

    response = client.get("/api/stores")

    assert response.status_code == 200
    store_codes = {store["external_code"] for store in response.json()}
    assert {"HDR-001", "NTY-001", "TLV-001"}.issubset(store_codes)


def test_get_forecast_returns_items_after_generation(db_session: Session) -> None:
    target_date = date(2027, 1, 17)
    generate_forecast(db_session, target_date)
    store_id = db_session.scalar(select(StoreProduct.store_id).order_by(StoreProduct.store_id))
    client = TestClient(app)

    response = client.get(f"/api/forecasts?store_id={store_id}&date={target_date.isoformat()}")

    assert response.status_code == 200
    payload = response.json()
    assert payload["store"]["id"] == store_id
    assert payload["date"] == target_date.isoformat()
    assert len(payload["items"]) > 0
    assert {"hour", "product", "predicted_quantity"}.issubset(payload["items"][0])
