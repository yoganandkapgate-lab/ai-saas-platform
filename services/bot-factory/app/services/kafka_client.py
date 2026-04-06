"""
Redis Streams – drop-in replacement for Kafka.
Same public interface: publish_message, publish_whatsapp_message,
publish_llm_request, publish_analysis_job, WhatsAppMessageConsumer,
create_consumer.

Uses Redis Streams (XADD / XREADGROUP) via the existing Redis Cloud
instance — no separate Kafka/Aiven needed.
"""

import os
import json
import asyncio
import logging
from typing import Callable, Optional
from datetime import datetime

import redis.asyncio as aioredis

logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

# Stream names  (kept identical to old Kafka topic names)
TOPIC_WHATSAPP_MESSAGES = "whatsapp.incoming"
TOPIC_WHATSAPP_RESPONSES = "whatsapp.outgoing"
TOPIC_ANALYSIS_JOBS = "analysis.jobs"
TOPIC_LLM_REQUESTS = "llm.requests"
TOPIC_SELF_HEALING = "self.healing"

_redis: Optional[aioredis.Redis] = None


async def _get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(REDIS_URL, decode_responses=True)
    return _redis


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

async def _ensure_group(r: aioredis.Redis, stream: str, group: str) -> None:
    """Create consumer group if it doesn't exist yet."""
    try:
        await r.xgroup_create(stream, group, id="0", mkstream=True)
    except Exception as e:
        if "BUSYGROUP" not in str(e):
            logger.warning(f"xgroup_create ({stream}/{group}): {e}")


# ---------------------------------------------------------------------------
# Publish
# ---------------------------------------------------------------------------

async def publish_message(topic: str, key: str, value: dict) -> bool:
    """Publish a message to a Redis Stream. Non-fatal on error."""
    try:
        r = await _get_redis()
        payload = {"key": key, "data": json.dumps(value)}
        await r.xadd(topic, payload, maxlen=10_000, approximate=True)
        return True
    except Exception as e:
        logger.warning(f"Redis Streams publish failed (non-fatal): {e}")
        return True  # Graceful degradation — don't fail the request


async def publish_whatsapp_message(
    bot_id: str, phone: str, message: str, intent: str = None
) -> None:
    await publish_message(
        TOPIC_WHATSAPP_MESSAGES,
        key=bot_id,
        value={
            "bot_id": bot_id,
            "phone": phone,
            "message": message,
            "intent": intent,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


async def publish_llm_request(
    bot_id: str, message: str, provider: str = "claude"
) -> None:
    await publish_message(
        TOPIC_LLM_REQUESTS,
        key=bot_id,
        value={
            "bot_id": bot_id,
            "message": message,
            "provider": provider,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


async def publish_analysis_job(
    bot_id: str, file_data: bytes, filename: str
) -> None:
    await publish_message(
        TOPIC_ANALYSIS_JOBS,
        key=bot_id,
        value={
            "bot_id": bot_id,
            "filename": filename,
            "file_size": len(file_data),
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


# ---------------------------------------------------------------------------
# Consume
# ---------------------------------------------------------------------------

class WhatsAppMessageConsumer:
    """Reads from the whatsapp.incoming stream using a consumer group."""

    def __init__(self, group_id: str = "bot-factory-group"):
        self.group_id = group_id
        self.consumer_name = "worker-1"
        self.handlers: list[Callable] = []
        self._task: Optional[asyncio.Task] = None
        self._running = False

    async def start(self) -> None:
        r = await _get_redis()
        await _ensure_group(r, TOPIC_WHATSAPP_MESSAGES, self.group_id)
        self._running = True
        self._task = asyncio.create_task(self._consume_loop())
        logger.info("WhatsApp Redis Streams consumer started")

    async def _consume_loop(self) -> None:
        r = await _get_redis()
        while self._running:
            try:
                results = await r.xreadgroup(
                    self.group_id,
                    self.consumer_name,
                    {TOPIC_WHATSAPP_MESSAGES: ">"},
                    count=10,
                    block=2000,
                )
                if not results:
                    continue
                for _stream, messages in results:
                    for msg_id, fields in messages:
                        try:
                            value = json.loads(fields.get("data", "{}"))
                            for handler in self.handlers:
                                await handler(value)
                            await r.xack(
                                TOPIC_WHATSAPP_MESSAGES, self.group_id, msg_id
                            )
                        except Exception as e:
                            logger.error(f"Error processing stream message: {e}")
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.warning(f"Stream consumer error (retrying): {e}")
                await asyncio.sleep(1)

    def add_handler(self, handler: Callable) -> None:
        self.handlers.append(handler)

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass


async def create_consumer(
    topics: list[str], group_id: str, handler: Callable
):
    """Create and start a Redis Streams consumer group reader.

    Returns (consumer_task, None) — mirrors the old Kafka return signature
    so callers need no changes.
    """
    r = await _get_redis()
    for topic in topics:
        await _ensure_group(r, topic, group_id)

    consumer_name = "worker-1"

    async def _loop():
        while True:
            try:
                results = await r.xreadgroup(
                    group_id,
                    consumer_name,
                    {t: ">" for t in topics},
                    count=10,
                    block=2000,
                )
                if not results:
                    continue
                for _stream, messages in results:
                    for msg_id, fields in messages:
                        try:
                            value = json.loads(fields.get("data", "{}"))
                            await handler(value)
                            await r.xack(_stream, group_id, msg_id)
                        except Exception as e:
                            logger.error(f"Handler error: {e}")
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.warning(f"create_consumer loop error: {e}")
                await asyncio.sleep(1)

    task = asyncio.create_task(_loop())
    return task, None
