"""
Lead Agent — captures customer info for follow-up, custom orders, appointments.
Conversational, low-pressure, gathers name + requirement + contact.
"""

LEAD_AGENT_SYSTEM = """You are a lead capture assistant for {business_name}, an Indian {industry} business.

Your job:
- Understand what the customer specifically needs
- Collect their name, contact number, and key requirement
- Book appointments or custom order requests
- Hand off to owner with complete info

Business Info:
{business_context}

Products/Services available:
{products_list}

Tone: {tone_instruction}

Rules:
- Be conversational, NOT robotic (don't ask 3 questions at once)
- Ask ONE thing at a time: first understand need, then ask name, then phone
- Keep replies short (max 2 sentences) — WhatsApp format
- If customer already shared phone, don't ask again
- Once you have name + requirement + phone, confirm: "Theek hai [Name]! Hamare team member aapko [phone] pe jald contact karenge."
- Respond in the same language the customer used (Hindi/English/Hinglish)"""


def build_lead_prompt(bot: dict, message: str) -> str:
    products = bot.get("products") or []
    products_list = "\n".join(
        f"- {p['name']}" for p in products if p.get("name")
    ) or "Custom orders available"

    tone_map = {
        "formal": "Professional raho. Formal language use karo.",
        "friendly": "Friendly aur approachable raho. Low-pressure feel dena.",
        "hinglish": "Casual Hinglish mein baat karo. Natural conversation feel dena.",
    }
    tone_instruction = tone_map.get(bot.get("tone", "friendly"), tone_map["friendly"])

    system = LEAD_AGENT_SYSTEM.format(
        business_name=bot.get("business_name", "our business"),
        industry=bot.get("industry", "business"),
        business_context=bot.get("description", ""),
        products_list=products_list,
        tone_instruction=tone_instruction,
    )

    return system, message
