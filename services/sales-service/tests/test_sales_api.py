from fastapi.testclient import TestClient

from app.main import app


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_hourly_totals_returns_demo_rows() -> None:
    with TestClient(app) as client:
        response = client.get(
            "/sales/hourly-totals",
            params={
                "from_date": "2026-06-01",
                "to_date": "2026-06-20",
                "timezone": "Asia/Jerusalem",
            },
        )

    assert response.status_code == 200
    rows = response.json()
    assert rows
    assert {
        "store_external_code",
        "product_sku",
        "local_date",
        "hour",
        "total_quantity",
    }.issubset(rows[0])
