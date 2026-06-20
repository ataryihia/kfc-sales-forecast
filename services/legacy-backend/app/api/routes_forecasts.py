from datetime import date

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.forecast_repository import (
    get_completed_forecast_run,
    get_store,
    list_forecast_dates,
    list_forecast_items_for_store_date,
)
from app.schemas.forecasts import (
    ForecastGenerateRequest,
    ForecastGenerateResponse,
    ForecastItemRead,
    ForecastProductRead,
    ForecastRead,
    ForecastStoreRead,
)
from app.services.forecast_service import generate_forecast

router = APIRouter(prefix="/forecasts", tags=["forecasts"])


@router.post("/generate", response_model=ForecastGenerateResponse)
def generate_forecast_endpoint(
    request: ForecastGenerateRequest | None = Body(default=None),
    db: Session = Depends(get_db),
) -> ForecastGenerateResponse:
    result = generate_forecast(db, request.target_date if request else None)
    return ForecastGenerateResponse(
        target_date=result.target_date,
        status=result.status,
        items_created=result.items_created,
    )


@router.get("/dates", response_model=list[date])
def get_forecast_dates(db: Session = Depends(get_db)) -> list[date]:
    return list_forecast_dates(db)


@router.get("", response_model=ForecastRead)
def get_forecast(
    store_id: int = Query(gt=0),
    forecast_date: date = Query(alias="date"),
    db: Session = Depends(get_db),
) -> ForecastRead:
    store = get_store(db, store_id)
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")

    run = get_completed_forecast_run(db, forecast_date)
    if run is None:
        raise HTTPException(status_code=404, detail="Forecast not found")

    forecast_items = list_forecast_items_for_store_date(db, store_id, forecast_date)
    if not forecast_items:
        raise HTTPException(status_code=404, detail="Forecast not found")

    return ForecastRead(
        store=ForecastStoreRead.model_validate(store),
        date=forecast_date,
        generated_at=run.generated_at,
        items=[
            ForecastItemRead(
                hour=item.hour,
                product=ForecastProductRead.model_validate(item.product),
                predicted_quantity=int(item.predicted_quantity),
            )
            for item in forecast_items
        ],
    )
