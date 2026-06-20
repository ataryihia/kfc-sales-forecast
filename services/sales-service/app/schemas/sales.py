from datetime import date

from pydantic import BaseModel


class HourlySalesTotalRead(BaseModel):
    store_external_code: str
    product_sku: str
    local_date: date
    hour: int
    total_quantity: int
