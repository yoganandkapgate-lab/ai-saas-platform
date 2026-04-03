import os
from anthropic import Anthropic

client = Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))

async def generate_bot(bot_id: str) -> dict:
    from app.services.intake import IntakeResult
    
    result = {
        "id": bot_id,
        "status": "ready",
        "progress": "customizing"
    }
    
    return result

async def call_claude(prompt: str, max_tokens: int = 1024) -> str:
    message = client.messages.create(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text