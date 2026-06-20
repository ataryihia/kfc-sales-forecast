from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.main import app
from app.models.forecast import ForecastItem


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_generate_forecast_and_retrieve_items() -> None:
    target_date = date(2027, 2, 1)
    with TestClient(app) as client:
        generate_response = client.post("/forecasts/generate", json={"target_date": target_date.isoformat()})

        assert generate_response.status_code == 200
        assert generate_response.json()["items_created"] == 288

        forecast_response = client.get(
            "/forecasts",
            params={"store_external_code": "HDR-001", "date": target_date.isoformat()},
        )

    assert forecast_response.status_code == 200
    payload = forecast_response.json()
    assert payload["store_external_code"] == "HDR-001"
    assert payload["items"]
    assert payload["items"][0]["product"]["sku"]


def test_regeneration_is_idempotent() -> None:
    target_date = date(2027, 2, 2)
    with TestClient(app) as client:
        first_response = client.post("/forecasts/generate", json={"target_date": target_date.isoformat()})
        second_response = client.post("/forecasts/generate", json={"target_date": target_date.isoformat()})

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert first_response.json()["items_created"] == second_response.json()["items_created"]

    with SessionLocal() as db:
        item_count = db.scalar(select(func.count(ForecastItem.id)).where(ForecastItem.forecast_date == target_date))

    assert item_count == second_response.json()["items_created"]
