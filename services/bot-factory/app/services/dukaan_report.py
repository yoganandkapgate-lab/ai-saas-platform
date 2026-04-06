"""
Dukaan CA Bot — Daily accounting report engine.
Uses Gemini 1.5 Flash (FREE tier) for bill scanning + report generation.

Flow:
  1. Dukandaar sends bill/receipt photo on Telegram
  2. Gemini Vision extracts items, qty, price from image
  3. Data stored in Redis (accumulated per day per chat_id)
  4. At 7 PM IST → generate full CA report and send via Telegram
"""

import os
import json
import logging
from datetime import datetime, date
from zoneinfo import ZoneInfo

import httpx
from google import genai
from google.genai import types

from app.config import get_redis

logger = logging.getLogger(__name__)

IST = ZoneInfo("Asia/Kolkata")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


# ---------------------------------------------------------------------------
# Redis keys
# ---------------------------------------------------------------------------

def _day_key(chat_id: int | str, day: str = None) -> str:
    day = day or date.today().isoformat()
    return f"dukaan:{chat_id}:{day}"

def _meta_key(chat_id: int | str) -> str:
    return f"dukaan:meta:{chat_id}"


# ---------------------------------------------------------------------------
# Bill extraction via Gemini Vision (FREE)
# ---------------------------------------------------------------------------

async def extract_bill_from_image(image_bytes: bytes, mime_type: str = "image/jpeg") -> dict:
    """
    Send bill/receipt image to Gemini Vision.
    Returns structured dict: {items, subtotal, gst_rate, gst_amount, grand_total, bill_type}
    """
    if not _client:
        return {"error": "GEMINI_API_KEY not set", "items": [], "grand_total": 0}

    prompt = """Yeh ek dukaan ka bill/receipt hai. Isse analyze karo aur SIRF JSON return karo, koi explanation nahi.

Format:
{
  "items": [
    {"name": "item name", "qty": number, "unit": "kg/piece/litre", "rate": price_per_unit, "total": total_price}
  ],
  "subtotal": total_before_tax,
  "gst_rate": gst_percentage_if_visible_else_0,
  "gst_amount": gst_amount_if_visible_else_0,
  "grand_total": final_total,
  "bill_type": "sale",
  "notes": ""
}

Agar koi value visible nahi: 0 use karo. Currency INR mein. bill_type = sale ya purchase."""

    import asyncio
    loop = asyncio.get_event_loop()

    def _call():
        return _client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
        ).text

    try:
        raw = await loop.run_in_executor(None, _call)
        raw = raw.strip()
        # Strip markdown code fences if present
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw.strip())
    except Exception as e:
        logger.error(f"Bill extraction failed: {e}")
        return {"error": str(e), "items": [], "grand_total": 0}


# ---------------------------------------------------------------------------
# Accumulate daily data in Redis
# ---------------------------------------------------------------------------

async def save_bill(chat_id: int, bill_data: dict) -> int:
    """Save extracted bill to Redis. Returns total bills saved today."""
    r = get_redis()
    key = _day_key(chat_id)

    existing_raw = r.get(key)
    existing = json.loads(existing_raw) if existing_raw else {
        "bills": [], "total_sales": 0, "total_purchases": 0
    }

    bill_type = bill_data.get("bill_type", "sale")
    grand_total = float(bill_data.get("grand_total", 0))

    existing["bills"].append({
        "time": datetime.now(IST).strftime("%H:%M"),
        "data": bill_data,
    })

    if bill_type == "purchase":
        existing["total_purchases"] = existing.get("total_purchases", 0) + grand_total
    else:
        existing["total_sales"] = existing.get("total_sales", 0) + grand_total

    r.setex(key, 7 * 24 * 3600, json.dumps(existing))
    return len(existing["bills"])


# ---------------------------------------------------------------------------
# Report generation (Gemini text, FREE)
# ---------------------------------------------------------------------------

async def generate_daily_report(chat_id: int, business_name: str = "Aapki Dukaan") -> str:
    """Generate full CA report for today."""
    r = get_redis()
    key = _day_key(chat_id)
    raw = r.get(key)
    today = datetime.now(IST).strftime("%d %B %Y")

    if not raw:
        return (
            f"📊 *{today} ki Report*\n\n"
            "Aaj koi bill scan nahi kiya gaya.\n"
            "Bill ki photo bhejein → main automatically calculate kar dunga! 📸"
        )

    data = json.loads(raw)
    bills = data.get("bills", [])
    total_sales = data.get("total_sales", 0)
    total_purchases = data.get("total_purchases", 0)

    # Aggregate items
    item_totals: dict[str, dict] = {}
    total_gst = 0.0
    customer_count = len([b for b in bills if b["data"].get("bill_type", "sale") == "sale"])

    for bill in bills:
        bd = bill["data"]
        total_gst += float(bd.get("gst_amount", 0))
        for item in bd.get("items", []):
            name = item.get("name", "Unknown")
            if name not in item_totals:
                item_totals[name] = {"qty": 0, "total": 0, "unit": item.get("unit", "")}
            item_totals[name]["qty"] += float(item.get("qty", 0))
            item_totals[name]["total"] += float(item.get("total", 0))

    gross_profit = total_sales - total_purchases
    profit_pct = (gross_profit / total_sales * 100) if total_sales > 0 else 0
    net_after_gst = gross_profit - total_gst
    top_items = sorted(item_totals.items(), key=lambda x: x[1]["total"], reverse=True)[:3]

    lines = [
        f"📊 *{business_name} — {today}*",
        "━━━━━━━━━━━━━━━━━━━━",
        "",
        "💰 *Sales Summary*",
        f"  Total Bikri:     ₹{total_sales:,.0f}",
        f"  Total Kharcha:   ₹{total_purchases:,.0f}",
        f"  Gross Profit:    ₹{gross_profit:,.0f} ({profit_pct:.1f}%)",
        "",
        "🧾 *Tax*",
        f"  GST Gaya:        ₹{total_gst:,.0f}",
        f"  GST ke baad:     ₹{net_after_gst:,.0f}",
        "",
        f"👥 Customers:       {customer_count}",
        f"🧾 Bills:           {len(bills)}",
    ]

    if top_items:
        lines += ["", "📦 *Top Items*"]
        for name, info in top_items:
            lines.append(f"  • {name}: {info['qty']:.1f} {info['unit']} → ₹{info['total']:,.0f}")

    if net_after_gst > 0:
        savings = net_after_gst * 0.10
        lines += [
            "",
            "💡 *CA Tip*",
            f"  Agar ₹{savings:,.0f} bachate ho aaj →",
            f"  Mahine mein: ₹{savings*30:,.0f}",
            f"  Saal mein:   ₹{savings*365:,.0f}",
        ]

    if total_purchases > total_sales * 0.7:
        lines += ["", "⚠️ *Warning:* Kharcha bahut zyada hai! Stock review karo."]

    lines += ["", "━━━━━━━━━━━━━━━━━━━━", "Kal bhi bilkul sahi! 🙏"]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Telegram helpers
# ---------------------------------------------------------------------------

async def download_telegram_photo(file_id: str) -> bytes:
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getFile",
            params={"file_id": file_id},
        )
        r.raise_for_status()
        file_path = r.json()["result"]["file_path"]
        r2 = await client.get(
            f"https://api.telegram.org/file/bot{TELEGRAM_BOT_TOKEN}/{file_path}"
        )
        r2.raise_for_status()
        return r2.content


async def send_telegram_message(chat_id: int, text: str):
    async with httpx.AsyncClient(timeout=10) as client:
        await client.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"},
        )


# ---------------------------------------------------------------------------
# Scheduler — 7 PM IST
# ---------------------------------------------------------------------------

async def send_evening_reports():
    """Send 7 PM reports to all active dukaan users."""
    r = get_redis()
    today = date.today().isoformat()
    keys = r.keys(f"dukaan:*:{today}")
    logger.info(f"Sending evening reports to {len(keys)} dukaans")

    for key in keys:
        try:
            chat_id = int(key.split(":")[1])
            meta_raw = r.get(_meta_key(chat_id))
            meta = json.loads(meta_raw) if meta_raw else {}
            business_name = meta.get("business_name", "Aapki Dukaan")
            report = await generate_daily_report(chat_id, business_name)
            await send_telegram_message(chat_id, report)
        except Exception as e:
            logger.error(f"Evening report failed for {key}: {e}")
