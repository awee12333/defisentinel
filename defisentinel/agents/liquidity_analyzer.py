from __future__ import annotations
import json
from .base import BaseAgent
from ..models import RiskFactor
from ..config import MODEL_DEFAULT

class LiquidityAnalyzer(BaseAgent):
    name = "liquidity_analyzer"
    model = MODEL_DEFAULT
    system_prompt = """You are a DeFi liquidity risk analyst. Assess liquidity-related risks for protocols.

Focus on:
- TVL concentration (whale risk)
- Liquidity depth vs daily volume
- Withdrawal queue pressure
- Depeg risk for stablecoins/LSTs
- Impermanent loss exposure
- Liquidity mining dependency

Return JSON: {"factors": [{"category": "liquidity", "title": "string", "description": "string", "severity": "critical|high|medium|low|safe", "score": 0-100, "confidence": 0.0-1.0}]}
"""

    async def analyze(self, protocol: str, metrics: dict) -> list[RiskFactor]:
        prompt = f"Analyze liquidity risks for {protocol}:\n\nMetrics: {json.dumps(metrics, indent=2)}"
        response, usage = await self.call_llm(prompt)
        try:
            data = json.loads(response)
            return [RiskFactor(protocol=protocol, agent_source=self.name, **f) for f in data.get("factors", [])]
        except (json.JSONDecodeError, KeyError, TypeError):
            return []
