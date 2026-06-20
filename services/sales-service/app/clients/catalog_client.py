from dataclasses import dataclass
import time

import httpx

from app.core.config import get_app_config


@dataclass(frozen=True)
class ActiveStoreProduct:
    store_external_code: str
    store_name: str
    product_sku: str
    product_name: str


def get_active_store_products() -> list[ActiveStoreProduct]:
    response = _get_with_retry(f"{get_app_config().catalog_service_url}/active-store-products")
    return [
        ActiveStoreProduct(
            store_external_code=item["store_external_code"],
            store_name=item["store_name"],
            product_sku=item["product_sku"],
            product_name=item["product_name"],
        )
        for item in response.json()
        if item.get("store_external_code")
    ]


def _get_with_retry(url: str, max_attempts: int = 10, delay_seconds: float = 1.0) -> httpx.Response:
    last_error: Exception | None = None
    for _ in range(max_attempts):
        try:
            response = httpx.get(url, timeout=15.0)
            response.raise_for_status()
            return response
        except (httpx.HTTPError, httpx.TimeoutException) as error:
            last_error = error
            time.sleep(delay_seconds)
    raise RuntimeError("Catalog service is not available") from last_error
