"""
LLM Routing Engine - Claude Primary + Llama Local Fallback.
Ensures zero-downtime AI responses.
"""

import os
import time
import asyncio
from typing import Optional
from datetime import datetime
from anthropic import Anthropic
import httpx

# Config
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")

# Local Llama - supports both local and Tailscale network
LOCAL_LLM_ENDPOINT = os.getenv("LOCAL_LLM_ENDPOINT", "http://localhost:11434/api/generate")
LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "llama3:8b")  # or llama3:70b for more power
LLM_TIMEOUT_MS = int(os.getenv("LLM_TIMEOUT_MS", "2000"))  # 2 seconds default

# Tailscale network detection
TAILSCALE_IP = os.getenv("TAILSCALE_IP")  # e.g., 100.64.100.1


class LLMRouter:
    """Route requests to Claude (primary) or Llama local (fallback)."""

    def __init__(self):
        self.claude = Anthropic(api_key=CLAUDE_API_KEY) if CLAUDE_API_KEY else None
        self.llm_requests_log = []  # Track for analytics

    async def generate(
        self,
        system_prompt: str,
        user_message: str,
        bot_id: str = None,
    ) -> tuple[str, str]:  # Returns (response, provider)
        """
        Try Claude first, fall back to Local Llama on failure.
        Returns (response_text, provider_name)
        """
        start_time = time.time()

        # Try Claude first
        if self.claude:
            try:
                response = await asyncio.wait_for(
                    self._call_claude(system_prompt, user_message),
                    timeout=LLM_TIMEOUT_MS / 1000,
                )
                self._log_request(bot_id, "claude", int((time.time() - start_time) * 1000), "success")
                return response, "claude"
            except (asyncio.TimeoutError, Exception) as e:
                print(f"Claude failed, falling back to Llama: {e}")

        # Fallback to Local Llama
        try:
            response = await self._call_llama(system_prompt, user_message)
            self._log_request(bot_id, "llama_local", int((time.time() - start_time) * 1000), "fallback")
            return response, "llama_local"
        except Exception as e:
            self._log_request(bot_id, "failed", int((time.time() - start_time) * 1000), "error")
            return "Sorry, I'm experiencing technical difficulties. Please try again later.", "failed"

    async def _call_claude(self, system_prompt: str, user_message: str) -> str:
        """Call Claude API."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: self.claude.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=1024,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
            ).content[0].text
        )

    async def _call_llama(self, system_prompt: str, user_message: str) -> str:
        """Call local Llama 3 via Ollama API (supports local or Tailscale network)."""
        full_prompt = f"System: {system_prompt}\n\nUser: {user_message}"

        async with httpx.AsyncClient(timeout=60.0) as client:  # Longer timeout for local GPU
            response = await client.post(
                LOCAL_LLM_ENDPOINT,
                json={
                    "model": LOCAL_LLM_MODEL,
                    "prompt": full_prompt,
                    "stream": False,
                },
            )
            if response.status_code != 200:
                raise Exception(f"Llama API error: {response.status_code}")
            return response.json().get("response", "No response from Llama")

    def _log_request(self, bot_id: Optional[str], provider: str, latency_ms: int, status: str):
        """Log LLM request for analytics."""
        self.llm_requests_log.append({
            "bot_id": bot_id,
            "provider": provider,
            "latency_ms": latency_ms,
            "status": status,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def get_stats(self) -> dict:
        """Get LLM routing stats."""
        total = len(self.llm_requests_log)
        claude_count = sum(1 for r in self.llm_requests_log if r["provider"] == "claude")
        llama_count = sum(1 for r in self.llm_requests_log if r["provider"] == "llama_local")
        failed_count = sum(1 for r in self.llm_requests_log if r["status"] == "error")

        return {
            "total_requests": total,
            "claude_requests": claude_count,
            "llama_fallbacks": llama_count,
            "failed_requests": failed_count,
            "fallback_rate": round(llama_count / total * 100, 1) if total > 0 else 0,
        }


# Global router instance
llm_router = LLMRouter()


# Convenience function
async def generate_response(
    system_prompt: str,
    user_message: str,
    bot_id: str = None,
) -> tuple[str, str]:
    """Generate AI response with automatic failover."""
    return await llm_router.generate(system_prompt, user_message, bot_id)