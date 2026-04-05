import uuid
from datetime import datetime, timezone
from app.db import saveBot


async def process_intake(form) -> dict:
    customer_id = str(uuid.uuid4())
    bot_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    bot = {
        "id": bot_id,
        "customer_id": customer_id,
        "business_name": form.business_name,
        "industry": form.industry,
        "whatsapp_number": form.whatsapp_number,
        "email": form.email,
        "description": form.description,
        "products": form.products,
        "tone": form.tone,
        "status": "generating",
        "progress": "analyzing",
        "created_at": now,
    }

    await saveBot(bot)
    return bot
