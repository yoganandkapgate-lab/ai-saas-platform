import asyncpg
import os
import json
from typing import Optional

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ai_saas")

_pool: Optional[asyncpg.Pool] = None


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(DATABASE_URL)
    return _pool


async def saveBot(bot: dict):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO customers (id, business_name, whatsapp_number, email, status)
            VALUES ($1, $2, $3, $4, 'pending')
            ON CONFLICT (id) DO NOTHING
            """,
            bot["customer_id"],
            bot["business_name"],
            bot["whatsapp_number"],
            bot["email"],
        )
        await conn.execute(
            """
            INSERT INTO bots (
                id, customer_id, industry, description,
                products, tone, status, whatsapp_number, parameters
            )
            VALUES ($1, $2, $3, $4, $5::jsonb, $6, $7, $8, $9::jsonb)
            ON CONFLICT (id) DO UPDATE SET
                status = EXCLUDED.status,
                updated_at = NOW()
            """,
            bot["id"],
            bot["customer_id"],
            bot["industry"],
            bot.get("description", ""),
            json.dumps(bot.get("products", [])),
            bot["tone"],
            bot["status"],
            bot["whatsapp_number"],
            json.dumps(bot.get("parameters", {})),
        )


async def getBotById(bot_id: str) -> Optional[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT b.*, c.email, c.business_name
            FROM bots b
            JOIN customers c ON c.id = b.customer_id
            WHERE b.id = $1
            """,
            bot_id,
        )
        if not row:
            return None
        d = dict(row)
        for field in ("products", "faqs", "parameters"):
            if isinstance(d.get(field), str):
                d[field] = json.loads(d[field])
        return d


async def updateBotStatus(bot_id: str, status: str, progress: str = ""):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "UPDATE bots SET status = $1, updated_at = NOW() WHERE id = $2",
            status,
            bot_id,
        )


async def getBotByPhone(whatsapp_number: str) -> Optional[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT b.*, c.email, c.business_name
            FROM bots b
            JOIN customers c ON c.id = b.customer_id
            WHERE b.whatsapp_number = $1 AND b.status = 'ready'
            ORDER BY b.created_at DESC LIMIT 1
            """,
            whatsapp_number,
        )
        if not row:
            return None
        d = dict(row)
        for field in ("products", "faqs", "parameters"):
            if isinstance(d.get(field), str):
                d[field] = json.loads(d[field])
        return d


async def saveBotConfig(bot_id: str, greeting: str, faqs: list, fallback: str):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE bots SET
                greeting_message = $1,
                faqs = $2::jsonb,
                fallback_message = $3,
                status = 'ready',
                updated_at = NOW()
            WHERE id = $4
            """,
            greeting,
            json.dumps(faqs),
            fallback,
            bot_id,
        )
