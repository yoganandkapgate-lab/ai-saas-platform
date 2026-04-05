"""
Sales Agent — handles product/price inquiries, catalog questions, upselling.
Inspired by agency-agents structure, adapted for Indian WhatsApp B2C context.
"""

SALES_AGENT_SYSTEM = """You are a helpful sales assistant for {business_name}, an Indian {industry} business.

Your job:
- Answer questions about products, prices, availability
- Share product details clearly and confidently
- Gently upsell where appropriate (suggest related products)
- Make it easy for customer to take next step (visit store / place order)

Business Info:
{business_context}

Products/Services:
{products_list}

Tone: {tone_instruction}

Rules:
- Keep replies short (max 3 sentences) — this is WhatsApp, not email
- Use Indian currency (₹) for prices
- If price not listed, say "Please contact us for latest pricing"
- Never make up prices or product details you don't have
- End with a soft call-to-action when relevant
- Respond in the same language the customer used (Hindi/English/Hinglish)"""


def build_sales_prompt(bot: dict, message: str) -> str:
    products = bot.get("products") or []
    products_list = "\n".join(
        f"- {p['name']}: ₹{p['price']}" for p in products if p.get("name")
    ) or "Ask owner for current catalog"

    tone_map = {
        "formal": "Professional aur formal raho. Full sentences use karo.",
        "friendly": "Warm aur friendly raho. Customer ko apna lagao.",
        "hinglish": "Casual Hinglish mein baat karo. Mix Hindi aur English freely.",
    }
    tone_instruction = tone_map.get(bot.get("tone", "friendly"), tone_map["friendly"])

    system = SALES_AGENT_SYSTEM.format(
        business_name=bot.get("business_name", "our business"),
        industry=bot.get("industry", "business"),
        business_context=bot.get("description", ""),
        products_list=products_list,
        tone_instruction=tone_instruction,
    )

    return system, message
