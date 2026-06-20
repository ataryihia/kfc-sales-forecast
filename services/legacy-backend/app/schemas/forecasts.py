from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class ForecastGenerateRequest(BaseModel):
    target_date: date | None = None


class ForecastGenerateResponse(BaseModel):
    target_date: date
    status: str
    items_created: int


class ForecastStoreRead(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class ForecastProductRead(BaseModel):
    id: int
    name: str
    sku: str

    model_config = ConfigDict(from_attributes=True)


class ForecastItemRead(BaseModel):
    hour: int
    product: ForecastProductRead
    predicted_quantity: int


class ForecastRead(BaseModel):
    store: ForecastStoreRead
    date: date
    generated_at: datetime
    items: list[ForecastItemRead]
