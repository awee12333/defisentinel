import pytest
from defisentinel.agents.risk_scorer import RiskScorer
from defisentinel.models import RiskFactor

class TestRiskScorer:
    def setup_method(self):
        self.scorer = RiskScorer()

    def test_empty_factors(self):
        result = self.scorer.score("Test", [])
        assert result.overall_score == 0
        assert result.risk_level == "safe"

    def test_single_critical(self):
        factors = [RiskFactor(protocol="Test", category="smart_contract", title="Critical bug", description="", severity="critical", score=90, confidence=0.9, agent_source="test")]
        result = self.scorer.score("Test", factors)
        assert result.overall_score > 50
        assert result.risk_level in ("high", "critical")

    def test_multiple_low(self):
        factors = [
            RiskFactor(protocol="Test", category="liquidity", title="Low risk 1", description="", severity="low", score=10, confidence=0.7, agent_source="test"),
            RiskFactor(protocol="Test", category="market", title="Low risk 2", description="", severity="low", score=15, confidence=0.6, agent_source="test"),
        ]
        result = self.scorer.score("Test", factors)
        assert result.risk_level in ("low", "safe")

    def test_mixed_severity(self):
        factors = [
            RiskFactor(protocol="Test", category="smart_contract", title="High", description="", severity="high", score=70, confidence=0.9, agent_source="test"),
            RiskFactor(protocol="Test", category="liquidity", title="Medium", description="", severity="medium", score=40, confidence=0.8, agent_source="test"),
            RiskFactor(protocol="Test", category="market", title="Low", description="", severity="low", score=20, confidence=0.7, agent_source="test"),
        ]
        result = self.scorer.score("Test", factors)
        assert result.risk_level in ("low", "medium", "high")
        assert result.overall_score > 0
        assert len(result.factors) == 3

    def test_category_weighting(self):
        # smart_contract has higher weight than governance
        sc_factor = [RiskFactor(protocol="T", category="smart_contract", title="SC", description="", severity="high", score=50, confidence=0.9, agent_source="t")]
        gov_factor = [RiskFactor(protocol="T", category="governance", title="Gov", description="", severity="high", score=50, confidence=0.9, agent_source="t")]
        sc_result = self.scorer.score("T", sc_factor)
        gov_result = self.scorer.score("T", gov_factor)
        assert sc_result.overall_score > gov_result.overall_score
