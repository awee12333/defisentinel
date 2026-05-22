from __future__ import annotations
import json
from .base import BaseAgent
from ..models import RiskFactor
from ..config import MODEL_DEEP

class MarketAnalyzer(BaseAgent):
    name = "market_analyzer"
    model = MODEL_DEEP
    system_prompt = """You are a DeFi market risk analyst with deep expertise in crypto market dynamics. Assess market-related risks.

Focus on:
- Token price volatility and correlation
- Market manipulation vectors (wash trading, spoofing)
- Systemic contagion risk (if this protocol fails, what cascades?)
- Regulatory risk exposure
- Team/governance centralization risk
- Historical incident analysis

Return JSON: {"factors": [{"category": "market", "title": "string", "description": "string", "severity": "critical|high|medium|low|safe", "score": 0-100, "confidence": 0.0-1.0}]}
"""

    async def analyze(self, protocol: str, metrics: dict) -> list[RiskFactor]:
        prompt = f"Perform deep market risk analysis for {protocol}:\n\nMetrics: {json.dumps(metrics, indent=2)}\n\nConsider systemic risks, contagion vectors, and historical parallels."
        response, usage = await self.call_llm(prompt)
        try:
            data = json.loads(response)
            return [RiskFactor(protocol=protocol, agent_source=self.name, **f) for f in data.get("factors", [])]
        except (json.JSONDecodeError, KeyError, TypeError):
            return []
