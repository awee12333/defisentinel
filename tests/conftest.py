import pytest

@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test.db")

@pytest.fixture
def mock_llm_response():
    return {
        "choices": [{"message": {"content": '{"factors": [{"category": "smart_contract", "title": "Proxy upgrade risk", "description": "Admin key can upgrade without timelock", "severity": "high", "score": 65, "confidence": 0.85}]}'}}],
        "usage": {"prompt_tokens": 600, "completion_tokens": 150}
    }

@pytest.fixture
def mock_alert_response():
    return {
        "choices": [{"message": {"content": '{"alerts": [{"risk_level": "high", "title": "Upgrade risk detected", "description": "Protocol admin can upgrade contracts without timelock delay"}]}'}}],
        "usage": {"prompt_tokens": 400, "completion_tokens": 100}
    }
