"""Celery application configured through the shared environment settings."""

from celery import Celery

from app.core.config import get_settings

settings = get_settings()
celery_app = Celery(
    "devsphere",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[],
)
celery_app.conf.update(
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
