from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import JSONResponse
import os
import json
from app.services.intent_router import route_and_reply
from app.db import getBotByPhone

router = APIRouter()

VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN", os.getenv("WHATSAPP_WEBHOOK_VERIFY_TOKEN", "my_secret_token"))


@router.get("/webhook")
async def verify_webhook(request: Request):
    """Facebook webhook verification endpoint."""
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge
    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("/webhook")
async def receive_webhook(request: Request):
    """Handle incoming WhatsApp messages."""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(content={"status": "ok"}, status_code=200)

    entry = body.get("entry", [])
    if not entry:
        return JSONResponse(content={"status": "ok"}, status_code=200)

    for e in entry:
        changes = e.get("changes", [])
        for change in changes:
            value = change.get("value", {})
            messages = value.get("messages", [])

            for msg in messages:
                phone = msg.get("from")
                msg_id = msg.get("id")
                timestamp = msg.get("timestamp")

                # Get message text
                text = ""
                if msg.get("type") == "text":
                    text = msg.get("text", {}).get("body", "")
                elif msg.get("type") == "interactive":
                    # Handle button replies
                    button = msg.get("interactive", {}).get("button", {})
                    text = button.get("payload", "") or button.get("text", "")

                if not text:
                    continue

                # Find bot by phone number
                bot = await getBotByPhone(phone)
                if not bot:
                    # No bot found for this number - skip
                    continue

                # Get AI response
                try:
                    response = await route_and_reply(bot, text)
                except Exception as e:
                    response = bot.get("fallback_message") or "Sorry, something went wrong."

                # Send response back via WhatsApp
                await send_whatsapp_message(phone, response)

    return JSONResponse(content={"status": "ok"}, status_code=200)


async def send_whatsapp_message(to: str, message: str):
    """Send message via WhatsApp Business API."""
    import httpx

    token = os.getenv("META_WHATSAPP_TOKEN", os.getenv("WHATSAPP_TOKEN"))
    phone_id = os.getenv("META_PHONE_NUMBER_ID", os.getenv("WHATSAPP_PHONE_ID"))

    if not token or not phone_id:
        return

    url = f"https://graph.facebook.com/v18.0/{phone_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "text": {"body": message},
    }

    async with httpx.AsyncClient() as client:
        try:
            await client.post(url, headers=headers, json=data, timeout=10.0)
        except Exception:
            pass