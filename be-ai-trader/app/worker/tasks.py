import logging

from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task
def heartbeat() -> None:
    """Sample scheduled job: shows that the scheduler, Redis and the worker all run."""
    logger.info("Worker heartbeat")
