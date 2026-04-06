"""
Telegram webhook router — Dukaan CA Bot.

Setup (run once after deploy):
  curl "https://api.telegram.org/bot{TOKEN}/setWebhook?url=https://YOUR_URL/telegram/webhook"
"""

import json
import logging
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.services.dukaan_report import (
    extract_bill_from_image,
    save_bill,
    generate_daily_report,
    download_telegram_photo,
    send_telegram_message,
)
from app.config import get_redis

logger = logging.getLogger(__name__)
router = APIRouter()


# ---------------------------------------------------------------------------
# Webhook endpoint
# ---------------------------------------------------------------------------

@router.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": True})

    message = body.get("message") or body.get("edited_message")
    if not message:
        return JSONResponse({"ok": True})

    chat_id = message["chat"]["id"]
    text = message.get("text", "")
    photos = message.get("photo")

    # /start
    if text == "/start":
        await _handle_start(chat_id, message)

    # /report — manual report trigger
    elif text == "/report":
        await _handle_report(chat_id)

    # /setup — set business name
    elif text.startswith("/setup "):
        business_name = text[7:].strip()
        await _handle_setup(chat_id, business_name)

    # /help
    elif text == "/help":
        await _handle_help(chat_id)

    # Photo — bill/receipt scan
    elif photos:
        await _handle_photo(chat_id, photos)

    # Unknown text
    elif text:
        await send_telegram_message(
            chat_id,
            "📸 Bill ki photo bhejein ya /help likhein.",
        )

    return JSONResponse({"ok": True})


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------

async def _handle_start(chat_id: int, message: dict):
    first_name = message.get("from", {}).get("first_name", "")
    r = get_redis()
    meta_key = f"dukaan:meta:{chat_id}"
    if not r.get(meta_key):
        r.set(meta_key, json.dumps({"business_name": first_name or "Meri Dukaan"}))

    await send_telegram_message(
        chat_id,
        f"🙏 Namaste {first_name}! Main aapka *Digital CA* hun.\n\n"
        "*Main kya karta hun:*\n"
        "📸 Bill ki photo bhejein → main data extract karta hun\n"
        "📊 Sham 7 baje automatic report bhejta hun\n"
        "💰 Profit, loss, GST sab calculate karta hun\n\n"
        "*Commands:*\n"
        "/setup Sharma General Store — dukaan ka naam set karo\n"
        "/report — abhi ki report dekho\n"
        "/help — madad\n\n"
        "Shuru karte hain! Aaj ka pehla bill bhejein 👇",
        )


async def _handle_setup(chat_id: int, business_name: str):
    r = get_redis()
    meta_key = f"dukaan:meta:{chat_id}"
    existing_raw = r.get(meta_key)
    existing = json.loads(existing_raw) if existing_raw else {}
    existing["business_name"] = business_name
    r.set(meta_key, json.dumps(existing))

    await send_telegram_message(
        chat_id,
        f"✅ Dukaan ka naam set ho gaya: *{business_name}*\n\nAb bill bhejein! 📸",
    )


async def _handle_report(chat_id: int):
    r = get_redis()
    meta_raw = r.get(f"dukaan:meta:{chat_id}")
    meta = json.loads(meta_raw) if meta_raw else {}
    business_name = meta.get("business_name", "Aapki Dukaan")

    await send_telegram_message(chat_id, "⏳ Report bana raha hun...")
    report = await generate_daily_report(chat_id, business_name)
    await send_telegram_message(chat_id, report)


async def _handle_help(chat_id: int):
    await send_telegram_message(
        chat_id,
        "*Dukaan CA Bot — Help*\n\n"
        "📸 *Bill bhejne ka tarika:*\n"
        "Sirf bill ya receipt ki saaf photo lo aur bhej do.\n"
        "Main khud items, price, GST sab nikal lunga.\n\n"
        "*Commands:*\n"
        "/start — shuru karo\n"
        "/setup [naam] — dukaan ka naam set karo\n"
        "/report — aaj ki report abhi dekho\n"
        "/help — yeh message\n\n"
        "📊 *Automatic Report:* Roz sham 7 baje\n\n"
        "❓ Koi problem? Bill dobara bhejein.",
    )


async def _handle_photo(chat_id: int, photos: list):
    # Telegram sends multiple sizes — pick largest
    best = max(photos, key=lambda p: p.get("file_size", 0))
    file_id = best["file_id"]

    await send_telegram_message(chat_id, "🔍 Bill scan ho raha hai...")

    try:
        image_bytes = await download_telegram_photo(file_id)
        bill_data = await extract_bill_from_image(image_bytes)

        if "error" in bill_data and not bill_data.get("items"):
            await send_telegram_message(
                chat_id,
                "❌ Bill clearly nahi dikh raha. Dobara saaf photo bhejein.",
            )
            return

        count = await save_bill(chat_id, bill_data)

        grand_total = bill_data.get("grand_total", 0)
        items = bill_data.get("items", [])
        gst = bill_data.get("gst_amount", 0)
        bill_type = bill_data.get("bill_type", "sale")

        type_emoji = "💰" if bill_type == "sale" else "🛒"
        type_label = "Bikri" if bill_type == "sale" else "Kharcha"

        summary_lines = [
            f"✅ *Bill #{count} saved!*",
            f"{type_emoji} {type_label}: ₹{grand_total:,.0f}",
        ]
        if gst:
            summary_lines.append(f"🧾 GST: ₹{gst:,.0f}")
        if items:
            top = items[0]
            summary_lines.append(
                f"📦 Top item: {top.get('name')} × {top.get('qty')} {top.get('unit','')}"
            )
        summary_lines.append("\n📊 Sham 7 baje poori report milegi!")

        await send_telegram_message(chat_id, "\n".join(summary_lines))

    except Exception as e:
        logger.error(f"Photo handling error for chat {chat_id}: {e}")
        await send_telegram_message(
            chat_id,
            "❌ Kuch galat hua. Dobara try karein.",
        )
