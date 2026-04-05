import os
import json
from anthropic import Anthropic
from app.db import getBotById, updateBotStatus, saveBotConfig

client = Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))

TONE_GUIDE = {
    "formal": "formal and professional Hindi/English",
    "friendly": "warm and friendly Hindi/English",
    "hinglish": "casual Hinglish (mix of Hindi and English)",
}


async def generate_bot(bot_id: str) -> dict:
    bot = await getBotById(bot_id)
    if not bot:
        raise ValueError(f"Bot {bot_id} not found")

    await updateBotStatus(bot_id, "generating")

    try:
        config = await _generate_bot_config(bot)
        await saveBotConfig(
            bot_id,
            config["greeting_message"],
            config["faqs"],
            config["fallback_message"],
        )
        bot["status"] = "ready"
        bot.update(config)
        return bot
    except Exception:
        await updateBotStatus(bot_id, "error")
        raise


async def _generate_bot_config(bot: dict) -> dict:
    if os.getenv("MOCK_MODE", "false").lower() == "true":
        name = bot.get("business_name", "our store")
        products = bot.get("products") or []
        prod_list = ", ".join(p["name"] for p in products[:2] if p.get("name")) or "our products"
        return {
            "greeting_message": f"Namaste! Welcome to {name} 🙏 How can I help you today?",
            "faqs": [
                {"q": "What products do you have?", "a": f"We offer {prod_list} and more. Reply with product name for price!"},
                {"q": "What are your timings?", "a": "We are open Mon-Sat 9am to 8pm. Sunday 10am to 6pm."},
                {"q": "How to order?", "a": f"Just tell us what you need from {name} and we'll arrange delivery or pickup!"},
            ],
            "fallback_message": f"For more info, please call us directly. We'll be happy to help! 😊",
        }

    from app.prompts.industries import get_industry

    industry_key = bot.get("industry", "other")
    industry = get_industry(industry_key)

    products = bot.get("products") or []
    products_label = industry.get("products_label", "Products")
    products_text = "\n".join(
        f"- {p['name']}: ₹{p['price']}" for p in products if p.get("name")
    ) or "Ask owner for current list"

    tone = TONE_GUIDE.get(bot.get("tone", "friendly"), "warm and friendly")

    default_faqs = industry.get("default_faqs", [])
    default_faqs_text = "\n".join(
        f"- Q: {f['q']} → A: {f['a']}" for f in default_faqs
    )

    prompt = f"""You are configuring a WhatsApp bot for an Indian {industry.get('label', 'business')}.

Business Details:
- Name: {bot.get("business_name", "")}
- Industry: {industry.get('label', industry_key)}
- Description: {bot.get("description", "")}
- {products_label}: {products_text}
- Tone: {tone}

Industry default FAQs for reference (customize with actual business info):
{default_faqs_text}

Generate a JSON response with EXACTLY this structure (no extra keys):
{{
  "greeting_message": "Warm WhatsApp greeting (max 200 chars, mention business name)",
  "faqs": [
    {{"q": "Most common question 1 for this industry", "a": "Specific answer using business details"}},
    {{"q": "Most common question 2 for this industry", "a": "Specific answer using business details"}},
    {{"q": "Most common question 3 for this industry", "a": "Specific answer using business details"}}
  ],
  "fallback_message": "When bot cannot answer (max 100 chars, direct to owner/call)"
}}

Rules:
- Use {tone} tone throughout
- FAQs must be the 3 most common questions for THIS specific industry
- Replace placeholder values ({{timing}}, {{price}}, etc.) with actual info if available
- Keep messages WhatsApp-friendly (no markdown, concise)
- Include actual prices/details where available

Return ONLY valid JSON. No explanation, no markdown fences."""

    message = client.messages.create(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    text = message.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

    return json.loads(text)


async def get_bot_reply(message_text: str, bot: dict = None) -> str:
    """
    Generate a reply for an incoming WhatsApp message.
    Uses intent router when bot config is available.
    """
    from app.services.intent_router import route_and_reply

    if bot:
        return await route_and_reply(bot, message_text)

    # Fallback: generic reply when no bot config available
    message = client.messages.create(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
        max_tokens=256,
        messages=[{
            "role": "user",
            "content": f'A customer sent this WhatsApp message: "{message_text}"\n\nGenerate a helpful, concise reply (max 300 chars).'
        }],
    )
    return message.content[0].text.strip()