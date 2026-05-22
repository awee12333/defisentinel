from __future__ import annotations
import asyncio
import uuid
import json
from .agents.data_collector import DataCollectorAgent
from .agents.smart_contract_analyzer import SmartContractAnalyzer
from .agents.liquidity_analyzer import LiquidityAnalyzer
from .agents.market_analyzer import MarketAnalyzer
from .agents.risk_scorer import RiskScorer
from .agents.alert_generator import AlertGenerator
from .token_tracker import TokenTracker
from .models import RiskAssessment, RiskFactor, Alert
from .db import get_db

class RiskPipeline:
    """Orchestrator: runs risk analysis agents in parallel."""

    def __init__(self, db_path: str | None = None):
        self.run_id = uuid.uuid4().hex[:16]
        self.db_path = db_path
        self.tracker = TokenTracker(self.run_id, db_path)

    async def analyze(self, protocol_name: str) -> RiskAssessment:
        """Run full risk analysis pipeline for a protocol."""
        # Stage 1: Collect data (deterministic)
        collector = DataCollectorAgent()
        protocol = collector.get_protocol(protocol_name)
        if not protocol:
            return RiskAssessment(protocol=protocol_name, summary=f"Unknown protocol: {protocol_name}")
        
        metrics = collector.collect_metrics(protocol)

        # Stage 2: Parallel LLM analysis
        sc_agent = SmartContractAnalyzer(tracker=self.tracker)
        liq_agent = LiquidityAnalyzer(tracker=self.tracker)
        mkt_agent = MarketAnalyzer(tracker=self.tracker)

        all_factors: list[RiskFactor] = []
        try:
            results = await asyncio.gather(
                sc_agent.analyze(protocol_name, metrics),
                liq_agent.analyze(protocol_name, metrics),
                mkt_agent.analyze(protocol_name, metrics),
                return_exceptions=True,
            )
            for r in results:
                if isinstance(r, list):
                    all_factors.extend(r)
        finally:
            await sc_agent.close()
            await liq_agent.close()
            await mkt_agent.close()

        # Stage 3: Score (deterministic)
        scorer = RiskScorer()
        assessment = scorer.score(protocol_name, all_factors)

        # Stage 4: Generate alerts (LLM)
        alert_agent = AlertGenerator(tracker=self.tracker)
        try:
            alerts = await alert_agent.generate(assessment)
        except Exception:
            alerts = []
        finally:
            await alert_agent.close()

        assessment.summary = f"Risk assessment for {protocol_name}: {assessment.risk_level} ({assessment.overall_score}/100) with {len(all_factors)} risk factors identified."
        
        # Persist
        self._persist(assessment)
        return assessment

    def _persist(self, assessment: RiskAssessment):
        conn = get_db(self.db_path)
        conn.execute(
            "INSERT OR REPLACE INTO risk_assessments (run_id, protocol, overall_score, risk_level, factors_json, summary) VALUES (?,?,?,?,?,?)",
            (assessment.run_id, assessment.protocol, assessment.overall_score, assessment.risk_level,
             json.dumps([f.model_dump(mode="json") for f in assessment.factors]), assessment.summary)
        )
        conn.commit()
