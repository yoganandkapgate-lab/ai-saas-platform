"""
Intent Router — classifies incoming WhatsApp message and routes to correct agent.

Intents:
  greeting   → use bot's configured greeting_message
  sales      → SalesAgent (price/product queries)
  support    → SupportAgent (complaints/issues)
  lead       → LeadAgent (custom orders/appointments/bulk)
  faq        → answer from bot's configured FAQs
  fallback   → bot's configured fallback_message
"""

import json
import os
from anthropic import Anthropic
from app.prompts.sales_agent import build_sales_prompt
from app.prompts.support_agent import build_support_prompt
from app.prompts.lead_agent import build_lead_prompt
from app.prompts.marketing_agent import build_marketing_prompt
from app.prompts.operations_agent import build_operations_prompt

client = Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")

INTENT_PROMPT = """Classify this WhatsApp message into exactly ONE intent for a {industry} business.

Message: "{message}"

Intents:
- greeting: hi, hello, namaste, hey, start, shuru, kya hal
- sales: price, kitna, cost, buy, purchase, product, service, rate, available, stock, menu, room, property
- support: complaint, problem, issue, delay, return, refund, broken, galat, nahi aaya, late, cancel, wrong
- lead: custom order, bulk, appointment, booking, meeting, design, enquiry, quote, visit, demo, admission
- promotion: offer, discount, deal, sale, coupon, cashback, scheme, festive
- booking: table, seat, slot, schedule, time, date, appointment, reserve
- faq: how, kaise, timing, location, where, address, delivery, warranty, kab, hours, open
- fallback: anything else or unclear

Return ONLY a JSON object: {{"intent": "one_of_the_above", "confidence": 0.0_to_1.0}}"""


async def classify_intent(message: str, industry: str = "other") -> str:
    """Returns intent string: greeting | sales | support | lead | promotion | booking | faq | fallback"""
    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=64,
            messages=[{"role": "user", "content": INTENT_PROMPT.format(message=message, industry=industry)}],
        )
        text = resp.content[0].text.strip()
        data = json.loads(text)
        return data.get("intent", "fallback")
    except Exception:
        return "fallback"


async def route_and_reply(bot: dict, message: str) -> str:
    """
    Main entry point. Given a bot config and incoming message,
    returns the appropriate WhatsApp reply string.
    """
    industry = bot.get("industry", "other")
    intent = await classify_intent(message, industry)

    # Use pre-configured messages for simple intents
    if intent == "greeting":
        return bot.get("greeting_message") or f"Namaste! Welcome to {bot.get('business_name', 'our store')}. How can I help you?"

    if intent == "faq":
        return await _answer_from_faqs(bot, message)

    if intent == "fallback":
        return bot.get("fallback_message") or "Sorry, I couldn't understand. Please call us for help."

    # booking → operations agent
    if intent == "booking":
        system_prompt, user_message = build_operations_prompt(bot, message)
        return await _call_agent(system_prompt, user_message)

    # promotion → marketing agent
    if intent == "promotion":
        system_prompt, user_message = build_marketing_prompt(bot, message)
        return await _call_agent(system_prompt, user_message)

    # Route to specialized agent
    system_prompt, user_message = _get_agent_prompt(intent, bot, message)
    return await _call_agent(system_prompt, user_message)


def _get_agent_prompt(intent: str, bot: dict, message: str):
    if intent == "sales":
        return build_sales_prompt(bot, message)
    if intent == "support":
        return build_support_prompt(bot, message)
    if intent == "lead":
        return build_lead_prompt(bot, message)
    return build_sales_prompt(bot, message)


async def _call_agent(system_prompt: str, user_message: str) -> str:
    resp = client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    return resp.content[0].text.strip()


async def _answer_from_faqs(bot: dict, message: str) -> str:
    faqs = bot.get("faqs") or []
    if not faqs:
        return bot.get("fallback_message") or "Please contact us for more information."

    faqs_text = "\n".join(f"Q: {f['q']}\nA: {f['a']}" for f in faqs)
    prompt = f"""A customer asked: "{message}"

Answer using ONLY these FAQs for {bot.get('business_name', 'this business')}:
{faqs_text}

If the answer is in the FAQs, reply with just the answer (max 2 sentences).
If not found, say: "Iske baare mein humse directly contact karein."
Reply in the same language as the customer."""

    resp = client.messages.create(
        model=MODEL,
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.content[0].text.strip()
