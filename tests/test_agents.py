import pytest
import json
import httpx
import respx
from defisentinel.agents.smart_contract_analyzer import SmartContractAnalyzer
from defisentinel.agents.liquidity_analyzer import LiquidityAnalyzer
from defisentinel.agents.market_analyzer import MarketAnalyzer
from defisentinel.agents.alert_generator import AlertGenerator
from defisentinel.token_tracker import TokenTracker
from defisentinel.models import RiskAssessment, RiskFactor

MOCK_SC_RESPONSE = {
    "choices": [{"message": {"content": json.dumps({"factors": [
        {"category": "smart_contract", "title": "Proxy upgrade risk", "description": "Admin can upgrade without timelock", "severity": "high", "score": 65, "confidence": 0.85}
    ]})}}],
    "usage": {"prompt_tokens": 600, "completion_tokens": 150}
}

MOCK_LIQ_RESPONSE = {
    "choices": [{"message": {"content": json.dumps({"factors": [
        {"category": "liquidity", "title": "TVL concentration", "description": "Top 5 wallets hold 40% of TVL", "severity": "medium", "score": 45, "confidence": 0.8}
    ]})}}],
    "usage": {"prompt_tokens": 500, "completion_tokens": 120}
}

MOCK_MKT_RESPONSE = {
    "choices": [{"message": {"content": json.dumps({"factors": [
        {"category": "market", "title": "Contagion risk", "description": "High correlation with ETH price", "severity": "medium", "score": 40, "confidence": 0.75}
    ]})}}],
    "usage": {"prompt_tokens": 700, "completion_tokens": 180}
}

MOCK_ALERT_RESPONSE = {
    "choices": [{"message": {"content": json.dumps({"alerts": [
        {"risk_level": "high", "title": "Upgrade risk", "description": "Admin key can upgrade without delay"}
    ]})}}],
    "usage": {"prompt_tokens": 400, "completion_tokens": 100}
}

@pytest.fixture
def tracker(db_path):
    return TokenTracker("test_run", db_path)

@pytest.mark.asyncio
class TestSmartContractAnalyzer:
    @respx.mock
    async def test_analyze(self, tracker):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_SC_RESPONSE))
        agent = SmartContractAnalyzer(tracker=tracker)
        factors = await agent.analyze("Aave", {"tvl": 12500000000})
        await agent.close()
        assert len(factors) == 1
        assert factors[0].category == "smart_contract"
        assert factors[0].severity == "high"

@pytest.mark.asyncio
class TestLiquidityAnalyzer:
    @respx.mock
    async def test_analyze(self, tracker):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_LIQ_RESPONSE))
        agent = LiquidityAnalyzer(tracker=tracker)
        factors = await agent.analyze("Aave", {"tvl": 12500000000})
        await agent.close()
        assert len(factors) == 1
        assert factors[0].category == "liquidity"

@pytest.mark.asyncio
class TestMarketAnalyzer:
    @respx.mock
    async def test_analyze(self, tracker):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_MKT_RESPONSE))
        agent = MarketAnalyzer(tracker=tracker)
        factors = await agent.analyze("Aave", {"tvl": 12500000000})
        await agent.close()
        assert len(factors) == 1
        assert factors[0].category == "market"

@pytest.mark.asyncio
class TestAlertGenerator:
    @respx.mock
    async def test_generate(self, tracker):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_ALERT_RESPONSE))
        agent = AlertGenerator(tracker=tracker)
        assessment = RiskAssessment(protocol="Aave", overall_score=55, risk_level="high", factors=[
            RiskFactor(protocol="Aave", category="smart_contract", title="Test", description="desc", severity="high", score=65, confidence=0.9, agent_source="test")
        ])
        alerts = await agent.generate(assessment)
        await agent.close()
        assert len(alerts) == 1
        assert alerts[0].risk_level == "high"
