"""Celery app: runs background jobs (worker) and starts them on time (beat).

Add a job in `app/worker/tasks.py`, and to `beat_schedule` below if it runs on a timer.
Jobs should call services, the same way controllers do.
"""

from celery import Celery
from celery.signals import setup_logging as celery_setup_logging

from app.core.config import settings
from app.core.logging import setup_logging

celery_app = Celery("ai_trader", broker=settings.REDIS_URL, include=["app.worker.tasks"])

celery_app.conf.update(
    timezone="UTC",
    task_ignore_result=True,  # no job needs to return a value yet
    broker_connection_retry_on_startup=True,
    beat_schedule={
        "heartbeat": {
            "task": "app.worker.tasks.heartbeat",
            "schedule": settings.HEARTBEAT_INTERVAL_SECONDS,
            # Drop old heartbeats, so they don't pile up while no worker is running.
            "options": {"expires": settings.HEARTBEAT_INTERVAL_SECONDS},
        },
    },
)


@celery_setup_logging.connect
def configure_logging(**_: object) -> None:
    """Use the API's log format and LOG_LEVEL instead of Celery's own."""
    setup_logging()
