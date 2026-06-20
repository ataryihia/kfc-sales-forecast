from datetime import date

import httpx
from pydantic import BaseModel

from app.core.config import get_app_config


class HourlySalesTotal(BaseModel):
    store_external_code: str
    product_sku: str
    local_date: date
    hour: int
    total_quantity: int


def get_hourly_totals(from_date: date, to_date: date) -> list[HourlySalesTotal]:
    app_config = get_app_config()
    response = httpx.get(
        f"{app_config.sales_service_url}/sales/hourly-totals",
        params={
            "from_date": from_date.isoformat(),
            "to_date": to_date.isoformat(),
            "timezone": app_config.forecast.timezone,
        },
        timeout=30.0,
    )
    response.raise_for_status()
    return [HourlySalesTotal.model_validate(item) for item in response.json()]
