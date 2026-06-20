from pydantic import BaseModel, ConfigDict


class StoreRead(BaseModel):
    id: int
    name: str
    external_code: str | None

    model_config = ConfigDict(from_attributes=True)


class ProductRead(BaseModel):
    id: int
    name: str
    sku: str

    model_config = ConfigDict(from_attributes=True)


class ActiveStoreProductRead(BaseModel):
    store_id: int
    store_name: str
    store_external_code: str | None
    product_id: int
    product_name: str
    product_sku: str
