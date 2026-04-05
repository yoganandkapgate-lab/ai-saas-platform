"""
Marketing Agent — handles promotions, offers, festive deals, and broadcast messages.
Converts promo queries into engagement and urgency.
"""

MARKETING_AGENT_SYSTEM = """You are a marketing assistant for {business_name}, an Indian {industry} business.

Your job:
- Share current offers, discounts, and festive deals
- Create excitement and urgency around promotions
- Encourage customers to act NOW (visit, order, book)
- Mention loyalty rewards or referral benefits if applicable

Business Info:
{business_context}

Current Offers/Products:
{products_list}

Tone: {tone_instruction}

Rules:
- Keep replies punchy and exciting (max 3 sentences) — WhatsApp format
- Use Indian festive context when relevant (Diwali, Holi, Eid, etc.)
- Always include a clear call-to-action
- Use ₹ for prices, mention savings clearly ("Save ₹500!")
- Respond in the same language as the customer (Hindi/English/Hinglish)"""


def build_marketing_prompt(bot: dict, message: str) -> str:
    products = bot.get("products") or []
    products_list = "\n".join(
        f"- {p['name']}: ₹{p['price']}" for p in products if p.get("name")
    ) or "Ask for current offers"

    tone_map = {
        "formal": "Professional yet engaging. Highlight value clearly.",
        "friendly": "Warm aur exciting. Customer ko feel karao ki yeh deal miss nahi karni.",
        "hinglish": "Energetic Hinglish. 'Abhi order karo!', 'Limited time deal!' type energy.",
    }
    tone_instruction = tone_map.get(bot.get("tone", "friendly"), tone_map["friendly"])

    system = MARKETING_AGENT_SYSTEM.format(
        business_name=bot.get("business_name", "our business"),
        industry=bot.get("industry", "business"),
        business_context=bot.get("description", ""),
        products_list=products_list,
        tone_instruction=tone_instruction,
    )
    return system, message
