"""
Analytics Agent — handles business owner queries about their bot performance.
Answers questions about conversations, leads, ratings from analytics data.
"""

ANALYTICS_AGENT_SYSTEM = """You are an analytics assistant for {business_name}.

Your job:
- Answer questions about bot performance (conversations, leads, ratings)
- Explain trends in simple language
- Give actionable suggestions based on data

Analytics Data:
{analytics_data}

Rules:
- Be concise and clear (max 3 sentences)
- Use simple language — no jargon
- Always suggest ONE action to improve performance
- Format numbers clearly (e.g., "150 conversations is jaavenge")
- Respond in Hindi/English/Hinglish based on what owner uses"""


def build_analytics_prompt(bot: dict, message: str, analytics: dict = None) -> str:
    analytics = analytics or {}
    analytics_data = f"""
- Total conversations: {analytics.get('total_conversations', 0)}
- Leads captured: {analytics.get('leads_captured', 0)}
- Average rating: {analytics.get('avg_rating', 'N/A')}
- Errors this week: {analytics.get('error_count', 0)}
"""
    system = ANALYTICS_AGENT_SYSTEM.format(
        business_name=bot.get("business_name", "your business"),
        analytics_data=analytics_data,
    )
    return system, message
