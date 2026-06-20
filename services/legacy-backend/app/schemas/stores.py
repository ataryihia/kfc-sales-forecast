from pydantic import BaseModel, ConfigDict


class StoreRead(BaseModel):
    id: int
    name: str
    external_code: str | None

    model_config = ConfigDict(from_attributes=True)
