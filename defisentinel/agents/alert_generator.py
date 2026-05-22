from __future__ import annotations
import json
from .base import BaseAgent
from ..models import RiskAssessment, Alert
from ..config import MODEL_DEFAULT

class AlertGenerator(BaseAgent):
    name = "alert_generator"
    model = MODEL_DEFAULT
    system_prompt = """You are a DeFi risk alert system. Generate concise, actionable alerts for protocol risks.

Given a risk assessment, generate alerts for any factors with severity >= medium.
Each alert should be clear, specific, and actionable.

Return JSON: {"alerts": [{"risk_level": "critical|high|medium", "title": "string", "description": "string"}]}
"""

    async def generate(self, assessment: RiskAssessment) -> list[Alert]:
        factors_text = "\n".join([f"- [{f.severity.upper()}] {f.title}: {f.description[:80]}" for f in assessment.factors[:10]])
        prompt = f"Generate alerts for {assessment.protocol} (overall risk: {assessment.overall_score}/100, level: {assessment.risk_level}):\n\n{factors_text}"
        response, usage = await self.call_llm(prompt, temperature=0.3)
        try:
            data = json.loads(response)
            return [Alert(protocol=assessment.protocol, **a) for a in data.get("alerts", [])]
        except (json.JSONDecodeError, KeyError, TypeError):
            return []
