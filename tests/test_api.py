import pytest
from fastapi.testclient import TestClient
from defisentinel.api.app import app

class TestAPI:
    def setup_method(self):
        self.client = TestClient(app)

    def test_status(self):
        resp = self.client.get("/api/status")
        assert resp.status_code == 200
        assert resp.json()["status"] == "healthy"

    def test_protocols(self):
        resp = self.client.get("/api/protocols")
        assert resp.status_code == 200
        assert len(resp.json()["protocols"]) >= 8

    def test_tokens(self):
        resp = self.client.get("/api/tokens")
        assert resp.status_code == 200

    def test_alerts(self):
        resp = self.client.get("/api/alerts")
        assert resp.status_code == 200
        assert "alerts" in resp.json()

    def test_assessments(self):
        resp = self.client.get("/api/assessments")
        assert resp.status_code == 200
