import pytest
import json
import httpx
import respx
from defisentinel.pipeline import RiskPipeline

MOCK_RESPONSE = {
    "choices": [{"message": {"content": json.dumps({"factors": [
        {"category": "smart_contract", "title": "Test risk", "description": "Test", "severity": "medium", "score": 40, "confidence": 0.8}
    ]})}}],
    "usage": {"prompt_tokens": 500, "completion_tokens": 150}
}

MOCK_ALERT = {
    "choices": [{"message": {"content": json.dumps({"alerts": [{"risk_level": "medium", "title": "Alert", "description": "Test alert"}]})}}],
    "usage": {"prompt_tokens": 300, "completion_tokens": 80}
}

@pytest.mark.asyncio
class TestPipeline:
    @respx.mock
    async def test_full_pipeline(self, db_path):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_RESPONSE))
        pipeline = RiskPipeline(db_path=db_path)
        result = await pipeline.analyze("Aave")
        assert result.protocol == "Aave"
        assert result.overall_score >= 0
        assert len(result.factors) >= 1

    @respx.mock
    async def test_unknown_protocol(self, db_path):
        pipeline = RiskPipeline(db_path=db_path)
        result = await pipeline.analyze("NonExistent")
        assert "Unknown" in result.summary
