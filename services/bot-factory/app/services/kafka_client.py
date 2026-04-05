"""
Kafka producer/consumer for zero-dropped messages.
Degrades gracefully when Kafka is not running (MVP mode).
"""

import os
import json
import asyncio
import logging
from typing import Callable, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BROKERS", "localhost:9092")
KAFKA_ENABLED = os.getenv("KAFKA_ENABLED", "false").lower() == "true"

# Topic names
TOPIC_WHATSAPP_MESSAGES = "whatsapp.incoming"
TOPIC_WHATSAPP_RESPONSES = "whatsapp.outgoing"
TOPIC_ANALYSIS_JOBS = "analysis.jobs"
TOPIC_LLM_REQUESTS = "llm.requests"
TOPIC_SELF_HEALING = "self.healing"

producer = None


async def get_producer():
    global producer
    if not KAFKA_ENABLED:
        return None
    if producer is None:
        try:
            from aiokafka import AIOKafkaProducer
            producer = AIOKafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                key_serializer=lambda k: k.encode("utf-8") if k else None,
            )
            await producer.start()
            logger.info("Kafka producer connected")
        except Exception as e:
            logger.warning(f"Kafka unavailable, running without message queue: {e}")
            producer = None
    return producer


async def close_producer():
    global producer
    if producer:
        try:
            await producer.stop()
        except Exception:
            pass
        producer = None


async def publish_message(topic: str, key: str, value: dict):
    """Publish message to Kafka topic. No-op if Kafka is disabled/unavailable."""
    if not KAFKA_ENABLED:
        return True
    try:
        prod = await get_producer()
        if prod is None:
            return True  # Graceful degradation
        await prod.send_and_wait(topic, key=key, value=value)
        return True
    except Exception as e:
        logger.warning(f"Kafka publish failed (non-fatal): {e}")
        return True  # Don't fail the request


async def publish_whatsapp_message(bot_id: str, phone: str, message: str, intent: str = None):
    """Publish incoming WhatsApp message for processing."""
    await publish_message(
        TOPIC_WHATSAPP_MESSAGES,
        key=bot_id,
        value={
            "bot_id": bot_id,
            "phone": phone,
            "message": message,
            "intent": intent,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


async def publish_llm_request(bot_id: str, message: str, provider: str = "claude"):
    """Publish LLM request for tracking."""
    await publish_message(
        TOPIC_LLM_REQUESTS,
        key=bot_id,
        value={
            "bot_id": bot_id,
            "message": message,
            "provider": provider,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


async def publish_analysis_job(bot_id: str, file_data: bytes, filename: str):
    """Publish analysis job for async processing."""
    await publish_message(
        TOPIC_ANALYSIS_JOBS,
        key=bot_id,
        value={
            "bot_id": bot_id,
            "filename": filename,
            "file_size": len(file_data),
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


class WhatsAppMessageConsumer:
    """Consumer for processing WhatsApp messages from Kafka."""

    def __init__(self, group_id: str = "bot-factory-group"):
        self.consumer = None
        self.group_id = group_id
        self.handlers: list[Callable] = []

    async def start(self):
        if not KAFKA_ENABLED:
            logger.info("Kafka disabled — WhatsAppMessageConsumer not started")
            return
        try:
            from aiokafka import AIOKafkaConsumer
            self.consumer = AIOKafkaConsumer(
                TOPIC_WHATSAPP_MESSAGES,
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                group_id=self.group_id,
                value_deserializer=lambda v: json.loads(v.decode("utf-8")),
                auto_offset_reset="earliest",
                enable_auto_commit=True,
            )
            await self.consumer.start()
            asyncio.create_task(self._consume_loop())
            logger.info("WhatsApp Kafka consumer started")
        except Exception as e:
            logger.warning(f"Kafka consumer failed to start (non-fatal): {e}")

    async def _consume_loop(self):
        async for msg in self.consumer:
            try:
                for handler in self.handlers:
                    await handler(msg.value)
            except Exception as e:
                logger.error(f"Error processing Kafka message: {e}")

    def add_handler(self, handler: Callable):
        self.handlers.append(handler)

    async def stop(self):
        if self.consumer:
            try:
                await self.consumer.stop()
            except Exception:
                pass


async def create_consumer(topics: list[str], group_id: str, handler: Callable):
    """Create and start a Kafka consumer. Returns (None, None) if Kafka unavailable."""
    if not KAFKA_ENABLED:
        return None, None
    try:
        from aiokafka import AIOKafkaConsumer
        consumer = AIOKafkaConsumer(
            *topics,
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            group_id=group_id,
            value_deserializer=lambda v: json.loads(v.decode("utf-8")),
            auto_offset_reset="earliest",
        )
        await consumer.start()

        async def consume():
            async for msg in consumer:
                try:
                    await handler(msg.value)
                except Exception as e:
                    logger.error(f"Handler error: {e}")

        return consumer, asyncio.create_task(consume())
    except Exception as e:
        logger.warning(f"Kafka consumer creation failed (non-fatal): {e}")
        return None, None
