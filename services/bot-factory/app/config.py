"""
Rate limiting + Redis + Celery configuration.
"""

import os
import redis
from slowapi import Limiter
from slowapi.util import get_remote_address
from celery import Celery

# Redis client
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

# Celery app
celery_app = Celery(
    "bot_factory",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["app.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 min max
)


def get_redis():
    return redis_client