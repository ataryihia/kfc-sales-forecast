from functools import lru_cache
import os
from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class BusinessHoursConfig(BaseModel):
    start: int = Field(ge=0, le=23)
    end: int = Field(ge=0, le=23)


class ForecastConfig(BaseModel):
    generation_time: str
    history_window_days: int = Field(gt=0)
    timezone: str
    business_hours: BusinessHoursConfig


class SchedulerConfig(BaseModel):
    enabled: bool


class DemoConfig(BaseModel):
    enabled: bool
    historical_sales_days: int = Field(gt=0)


class AppConfig(BaseModel):
    forecast: ForecastConfig
    scheduler: SchedulerConfig
    demo: DemoConfig


class Settings(BaseModel):
    database_url: str
    config_path: str


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "postgresql+psycopg://kfc:kfc@localhost:5432/kfc_forecast"),
        config_path=os.getenv("CONFIG_PATH", str(Path(__file__).resolve().parents[2] / "config.yaml")),
    )


@lru_cache
def get_app_config() -> AppConfig:
    config_path = Path(get_settings().config_path)
    with config_path.open("r", encoding="utf-8") as config_file:
        return AppConfig.model_validate(yaml.safe_load(config_file))
