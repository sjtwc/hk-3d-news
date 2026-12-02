"""Celery application and periodic schedule."""

from celery import Celery
from celery.schedules import crontab

from geo_news.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "geo_news",
    broker=settings.redis_url,
    backend=settings.redis_url,
)
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Hong_Kong",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    broker_connection_retry_on_startup=True,
    beat_schedule={
        "dispatch-due-sources": {
            "task": "geo_news.dispatch_due_sources",
            "schedule": 60.0,
        },
        "retention-purge": {
            "task": "geo_news.retention_purge",
            "schedule": crontab(hour=3, minute=0),
        },
        "refresh-markers": {
            "task": "geo_news.refresh_markers",
            "schedule": 300.0,
        },
    },
)
