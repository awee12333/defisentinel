from __future__ import annotations
import httpx
import json
from ..config import MIMO_API_KEY, MIMO_BASE_URL, MODEL_DEFAULT
from ..models import TokenUsage

class BaseAgent:
    name: str = "base"
    model: str = MODEL_DEFAULT
    system_prompt: str = "You are a helpful assistant."
    
    def __init__(self, tracker=None):
        self.tracker = tracker
        self._client = httpx.AsyncClient(
            base_url=MIMO_BASE_URL,
            headers={"Authorization": f"Bearer {MIMO_API_KEY}"},
            timeout=90.0
        )

    async def call_llm(self, user_prompt: str, temperature: float = 0.2) -> tuple[str, TokenUsage]:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "response_format": {"type": "json_object"},
        }
        resp = await self._client.post("/chat/completions", json=payload)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        prompt_t = usage.get("prompt_tokens", 0)
        completion_t = usage.get("completion_tokens", 0)
        token_usage = TokenUsage(
            agent_name=self.name, prompt_tokens=prompt_t,
            completion_tokens=completion_t, total_tokens=prompt_t + completion_t, model=self.model,
        )
        if self.tracker:
            self.tracker.record(self.name, prompt_t, completion_t, self.model)
        return content, token_usage

    async def close(self):
        await self._client.aclose()
