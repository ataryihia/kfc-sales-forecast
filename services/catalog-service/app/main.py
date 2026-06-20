from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes_catalog import router as catalog_router
from app.core.database import SessionLocal, create_tables, wait_for_database
from app.seed.reference_data import seed_reference_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    wait_for_database()
    create_tables()
    with SessionLocal() as db:
        seed_reference_data(db)
    yield


app = FastAPI(title="Catalog Service", version="0.1.0", lifespan=lifespan)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(catalog_router)
