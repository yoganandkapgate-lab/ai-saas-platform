from fastapi import APIRouter, HTTPException
from app.db import getBotById, get_pool

router = APIRouter()


@router.get("/{bot_id}/stats")
async def get_bot_stats(bot_id: str):
    """Get conversation stats for a bot."""
    bot = await getBotById(bot_id)
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")

    pool = await get_pool()
    async with pool.acquire() as conn:
        # Get message counts
        total = await conn.fetchval(
            "SELECT COUNT(*) FROM messages WHERE bot_id = $1",
            bot_id
        )
        incoming = await conn.fetchval(
            "SELECT COUNT(*) FROM messages WHERE bot_id = $1 AND direction = 'incoming'",
            bot_id
        )
        outgoing = await conn.fetchval(
            "SELECT COUNT(*) FROM messages WHERE bot_id = $1 AND direction = 'outgoing'",
            bot_id
        )

        # Get recent messages (last 20)
        recent = await conn.fetch(
            """
            SELECT direction, content, intent, created_at
            FROM messages
            WHERE bot_id = $1
            ORDER BY created_at DESC
            LIMIT 20
            """,
            bot_id
        )

        # Get intent distribution
        intents = await conn.fetch(
            """
            SELECT intent, COUNT(*) as count
            FROM messages
            WHERE bot_id = $1 AND intent IS NOT NULL
            GROUP BY intent
            ORDER BY count DESC
            LIMIT 10
            """,
            bot_id
        )

    return {
        "bot_id": bot_id,
        "business_name": bot.get("business_name"),
        "total_messages": total,
        "incoming_messages": incoming,
        "outgoing_messages": outgoing,
        "recent_messages": [dict(r) for r in recent],
        "intent_distribution": [dict(r) for r in intents],
    }


@router.get("/{bot_id}/leads")
async def get_bot_leads(bot_id: str):
    """Get leads captured for a bot (from lead intent messages)."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        leads = await conn.fetch(
            """
            SELECT content, created_at
            FROM messages
            WHERE bot_id = $1 AND intent = 'lead'
            ORDER BY created_at DESC
            LIMIT 50
            """,
            bot_id
        )
    return {"bot_id": bot_id, "leads": [dict(l) for l in leads]}