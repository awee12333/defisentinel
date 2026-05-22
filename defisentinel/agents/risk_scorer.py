from __future__ import annotations
from ..models import RiskFactor, RiskAssessment

class RiskScorer:
    """Deterministic agent: aggregates risk factors into overall score."""
    name = "risk_scorer"

    SEVERITY_WEIGHTS = {"critical": 25, "high": 15, "medium": 8, "low": 3, "safe": 0}
    CATEGORY_WEIGHTS = {"smart_contract": 1.5, "liquidity": 1.2, "market": 1.0, "oracle": 1.3, "governance": 0.8}

    def score(self, protocol: str, factors: list[RiskFactor]) -> RiskAssessment:
        if not factors:
            return RiskAssessment(protocol=protocol, overall_score=0, risk_level="safe", factors=[])

        total_score = 0
        for f in factors:
            base = self.SEVERITY_WEIGHTS.get(f.severity, 0)
            cat_weight = self.CATEGORY_WEIGHTS.get(f.category, 1.0)
            total_score += base * cat_weight * f.confidence

        # Normalize to 0-100
        max_possible = len(factors) * 25 * 1.5  # all critical, highest category weight
        overall = min(100, (total_score / max_possible) * 100) if max_possible > 0 else 0

        # Determine risk level
        if overall >= 75:
            level = "critical"
        elif overall >= 50:
            level = "high"
        elif overall >= 30:
            level = "medium"
        elif overall >= 10:
            level = "low"
        else:
            level = "safe"

        return RiskAssessment(
            protocol=protocol,
            overall_score=round(overall, 1),
            risk_level=level,
            factors=sorted(factors, key=lambda f: f.score, reverse=True),
        )
