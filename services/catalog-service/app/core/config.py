import os
from functools import lru_cache

from pydantic import BaseModel


class Settings(BaseModel):
    database_url: str


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "postgresql+psycopg://kfc:kfc@localhost:5432/catalog_db")
    )
