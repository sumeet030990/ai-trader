import logging

import pytest
from pydantic import ValidationError

from app.core.config import Settings, settings
from app.worker.celery_app import celery_app


def test_celery_uses_redis_from_settings():
    assert celery_app.conf.broker_url == settings.REDIS_URL


def test_heartbeat_interval_must_be_positive():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, HEARTBEAT_INTERVAL_SECONDS=0)


def test_every_scheduled_job_exists():
    celery_app.loader.import_default_modules()
    scheduled = {entry["task"] for entry in celery_app.conf.beat_schedule.values()}
    assert "app.worker.tasks.heartbeat" in scheduled
    assert scheduled <= set(celery_app.tasks)


def test_heartbeat_runs_on_the_configured_interval():
    entry = celery_app.conf.beat_schedule["heartbeat"]
    assert entry["schedule"] == settings.HEARTBEAT_INTERVAL_SECONDS


def test_heartbeat_job_writes_a_log_line(caplog):
    celery_app.loader.import_default_modules()
    with caplog.at_level(logging.INFO, logger="app.worker.tasks"):
        celery_app.tasks["app.worker.tasks.heartbeat"].apply().get()
    assert "Worker heartbeat" in caplog.text
