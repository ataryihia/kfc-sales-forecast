from dataclasses import dataclass

import httpx

from app.core.config import get_app_config


@dataclass(frozen=True)
class ActiveStoreProduct:
    store_external_code: str
    store_name: str
    product_sku: str
    product_name: str


def get_active_store_products() -> list[ActiveStoreProduct]:
    response = httpx.get(f"{get_app_config().catalog_service_url}/active-store-products", timeout=15.0)
    response.raise_for_status()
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
