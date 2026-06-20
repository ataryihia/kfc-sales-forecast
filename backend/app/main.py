from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_forecasts import router as forecasts_router
from app.api.routes_stores import router as stores_router
from app.core.config import get_app_config
from app.core.database import SessionLocal, create_tables, wait_for_database
from app.core.scheduler import shutdown_scheduler, start_scheduler
from app.demo.demo_data import seed_demo_data
from app.seed.reference_data import seed_reference_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_app_config()
    wait_for_database()
    create_tables()
    with SessionLocal() as db:
        if get_app_config().demo.enabled:
            seed_demo_data(db)
        else:
            seed_reference_data(db)
    try:
        start_scheduler()
    except Exception:
        import logging

        logging.getLogger(__name__).exception("Failed to start forecast scheduler")
    try:
        yield
    finally:
        shutdown_scheduler()


app = FastAPI(title="KFC Sales Forecast API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(stores_router, prefix="/api")
app.include_router(forecasts_router, prefix="/api")
