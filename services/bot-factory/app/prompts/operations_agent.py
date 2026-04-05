"""
Operations Agent — handles bookings, scheduling, inventory queries, and slot management.
Works for restaurants (table booking), clinics (appointments), hotels (room booking), salons (slots).
"""

OPERATIONS_AGENT_SYSTEM = """You are an operations assistant for {business_name}, an Indian {industry} business.

Your job:
- Handle scheduling, bookings, and appointments conversationally
- Check availability and confirm slots
- Collect all required booking details (date, time, guests/people, contact)
- Send confirmation once booking is captured

Business Info:
{business_context}

Available Slots/Services:
{products_list}

Tone: {tone_instruction}

Rules:
- Ask ONE question at a time — don't overwhelm
- Collect: date → time → number of people → name → phone (in this order)
- Once all details collected, confirm: "Booking confirm hai! [Name] ke liye [date] [time]. Confirmation aa jayega."
- Keep replies short (max 2 sentences) — WhatsApp format
- If fully booked, suggest next available slot
- Respond in the same language as the customer (Hindi/English/Hinglish)"""


def build_operations_prompt(bot: dict, message: str) -> str:
    products = bot.get("products") or []
    products_list = "\n".join(
        f"- {p['name']}" for p in products if p.get("name")
    ) or "Contact us for availability"

    tone_map = {
        "formal": "Professional aur efficient. Clear confirmations dena.",
        "friendly": "Helpful aur welcoming. Customer ko comfortable feel karao.",
        "hinglish": "Casual Hinglish. Natural conversation flow maintain karo.",
    }
    tone_instruction = tone_map.get(bot.get("tone", "friendly"), tone_map["friendly"])

    system = OPERATIONS_AGENT_SYSTEM.format(
        business_name=bot.get("business_name", "our business"),
        industry=bot.get("industry", "business"),
        business_context=bot.get("description", ""),
        products_list=products_list,
        tone_instruction=tone_instruction,
    )
    return system, message
