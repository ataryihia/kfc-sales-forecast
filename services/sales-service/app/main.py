from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes_sales import router as sales_router
from app.core.config import get_app_config
from app.core.database import SessionLocal, create_tables, wait_for_database
from app.demo.sales_generator import seed_demo_historical_sales


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_app_config()
    wait_for_database()
    create_tables()
    if get_app_config().demo.enabled:
        with SessionLocal() as db:
            seed_demo_historical_sales(db)
    yield


app = FastAPI(title="Sales Service", version="0.1.0", lifespan=lifespan)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(sales_router)
