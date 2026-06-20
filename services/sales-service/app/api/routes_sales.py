from datetime import date
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.config import get_app_config
from app.core.database import get_db
from app.schemas.sales import HourlySalesTotalRead
from app.services.hourly_totals_service import get_hourly_totals

router = APIRouter(prefix="/sales", tags=["sales"])


@router.get("/hourly-totals", response_model=list[HourlySalesTotalRead])
def get_sales_hourly_totals(
    from_date: date,
    to_date: date,
    timezone: str = Query(default_factory=lambda: get_app_config().forecast.timezone),
    db: Session = Depends(get_db),
) -> list[HourlySalesTotalRead]:
    if to_date < from_date:
        raise HTTPException(status_code=400, detail="to_date must be greater than or equal to from_date")
    try:
        ZoneInfo(timezone)
    except ZoneInfoNotFoundError as error:
        raise HTTPException(status_code=400, detail="Invalid timezone") from error
    return get_hourly_totals(db, from_date, to_date, timezone)
