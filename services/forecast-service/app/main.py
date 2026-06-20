from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes_forecasts import router as forecasts_router
from app.core.config import get_app_config
from app.core.database import create_tables, wait_for_database
from app.core.scheduler import shutdown_scheduler, start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_app_config()
    wait_for_database()
    create_tables()
    try:
        start_scheduler()
    except Exception:
        import logging

        logging.getLogger(__name__).exception("Failed to start forecast scheduler")
    try:
        yield
    finally:
        shutdown_scheduler()


app = FastAPI(title="Forecast Service", version="0.1.0", lifespan=lifespan)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(forecasts_router)
