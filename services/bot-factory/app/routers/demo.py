"""
Live demo bot — lets visitors try a bot before buying.
No auth required. Rate limited to 5 messages per IP.
"""

from fastapi import APIRouter, Request
from pydantic import BaseModel
from app.config import limiter
from slowapi import _rate_limit_exceeded_handler
import anthropic
import os

router = APIRouter()

DEMO_SYSTEM_PROMPT = """You are a demo WhatsApp bot for Bot Factory — an AI SaaS platform that builds WhatsApp bots for Indian businesses.

You are showcasing capabilities as a sample bot for a jewelry shop called "Mehta Jewellers".

Your role:
- Answer questions about jewelry (gold, diamond, silver)
- Show how you handle price inquiries, bookings, and FAQs
- Be helpful, friendly, and respond in Hinglish or English based on the user's language
- Keep responses short (2-4 lines max) — like a real WhatsApp message
- After 3-4 exchanges, mention: "Want a bot like this for your business? Visit botfactory.in"

Example behaviors:
- Price inquiry: Give realistic gold/diamond prices, mention they fluctuate
- Appointment: Offer to book a time slot
- Custom order: Ask for requirements, offer to connect with a jeweler
"""

client = anthropic.Anthropic(api_key=os.getenv("CLAUDE_API_KEY", ""))

# In-memory session store (MVP — use Redis for production)
demo_sessions: dict[str, list[dict]] = {}


class DemoMessage(BaseModel):
    session_id: str
    message: str


@router.post("/demo/chat")
@limiter.limit("10/minute")
async def demo_chat(request: Request, body: DemoMessage):
    session_id = body.session_id[:64]  # sanitize
    user_message = body.message[:500]  # max length

    # Get or create session history
    history = demo_sessions.get(session_id, [])

    # Limit session to 10 messages (demo only)
    if len(history) >= 20:
        return {
            "reply": "Demo session limit reached! Ready to build your own bot? Visit /onboard 🚀",
            "session_ended": True,
        }

    history.append({"role": "user", "content": user_message})

    try:
        response = client.messages.create(
            model=os.getenv("CLAUDE_MODEL", "claude-haiku-4-5-20251001"),
            max_tokens=200,
            system=DEMO_SYSTEM_PROMPT,
            messages=history,
        )
        reply = response.content[0].text
    except Exception:
        reply = "Namaste! Main Mehta Jewellers ka bot hoon. Aap gold, diamond ya silver ke baare mein kuch poochna chahte hain? 💍"

    history.append({"role": "assistant", "content": reply})
    demo_sessions[session_id] = history

    return {
        "reply": reply,
        "message_count": len(history) // 2,
        "session_ended": False,
    }


@router.delete("/demo/chat/{session_id}")
async def clear_demo_session(session_id: str):
    demo_sessions.pop(session_id[:64], None)
    return {"cleared": True}
