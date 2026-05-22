from __future__ import annotations
import json
from .base import BaseAgent
from ..models import RiskFactor
from ..config import MODEL_DEFAULT

class SmartContractAnalyzer(BaseAgent):
    name = "smart_contract_analyzer"
    model = MODEL_DEFAULT
    system_prompt = """You are a DeFi smart contract risk analyst. Analyze protocol data and assess smart contract risks.

Focus on:
- Upgrade proxy patterns (admin key risks)
- Access control centralization
- Oracle dependency and manipulation vectors
- Flash loan attack surfaces
- Reentrancy potential in composable protocols
- Time-lock and governance delay adequacy

Return JSON: {"factors": [{"category": "smart_contract", "title": "string", "description": "string", "severity": "critical|high|medium|low|safe", "score": 0-100, "confidence": 0.0-1.0}]}
"""

    async def analyze(self, protocol: str, metrics: dict) -> list[RiskFactor]:
        prompt = f"Analyze smart contract risks for {protocol}:\n\nMetrics: {json.dumps(metrics, indent=2)}"
        response, usage = await self.call_llm(prompt)
        try:
            data = json.loads(response)
            return [RiskFactor(protocol=protocol, agent_source=self.name, **f) for f in data.get("factors", [])]
        except (json.JSONDecodeError, KeyError, TypeError):
            return []
