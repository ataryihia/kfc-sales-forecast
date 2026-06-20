from datetime import date, datetime

from pydantic import BaseModel


class ForecastGenerateRequest(BaseModel):
    target_date: date | None = None


class ForecastGenerateResponse(BaseModel):
    target_date: date
    status: str
    items_created: int


class ForecastProductRead(BaseModel):
    id: int | None = None
    name: str
    sku: str


class ForecastItemRead(BaseModel):
    hour: int
    product: ForecastProductRead
    predicted_quantity: int


class ForecastRead(BaseModel):
    store_external_code: str
    store_name: str
    date: date
    generated_at: datetime
    items: list[ForecastItemRead]
