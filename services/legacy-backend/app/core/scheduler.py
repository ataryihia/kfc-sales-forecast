import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import get_app_config
from app.core.database import SessionLocal
from app.services.forecast_service import generate_forecast

logger = logging.getLogger("uvicorn.error")

_scheduler: BackgroundScheduler | None = None


def start_scheduler() -> None:
    global _scheduler

    app_config = get_app_config()
    if not app_config.scheduler.enabled:
        logger.info("Forecast scheduler is disabled")
        return

    hour, minute = _parse_generation_time(app_config.forecast.generation_time)
    scheduler = BackgroundScheduler(timezone=app_config.forecast.timezone)
    scheduler.add_job(
        _generate_tomorrow_forecast,
        CronTrigger(hour=hour, minute=minute, timezone=app_config.forecast.timezone),
        id="daily_forecast_generation",
        name="Daily forecast generation",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    _scheduler = scheduler
    logger.info(
        "Forecast scheduler started: daily at %s %s",
        app_config.forecast.generation_time,
        app_config.forecast.timezone,
    )


def shutdown_scheduler() -> None:
    global _scheduler

    if _scheduler is None:
        return

    try:
        _scheduler.shutdown(wait=False)
        logger.info("Forecast scheduler stopped")
    finally:
        _scheduler = None


def get_scheduler_job_ids() -> list[str]:
    if _scheduler is None:
        return []
    return [job.id for job in _scheduler.get_jobs()]


def _generate_tomorrow_forecast() -> None:
    with SessionLocal() as db:
        result = generate_forecast(db)
        logger.info(
            "Scheduled forecast completed for %s with %s items",
            result.target_date,
            result.items_created,
        )


def _parse_generation_time(generation_time: str) -> tuple[int, int]:
    hour_text, minute_text = generation_time.split(":", maxsplit=1)
    return int(hour_text), int(minute_text)
