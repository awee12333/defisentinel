import pytest
from defisentinel.agents.data_collector import DataCollectorAgent

class TestDataCollector:
    def setup_method(self):
        self.agent = DataCollectorAgent()

    def test_get_known_protocol(self):
        p = self.agent.get_protocol("Aave")
        assert p is not None
        assert p.name == "Aave"
        assert p.tvl > 0

    def test_get_unknown_protocol(self):
        p = self.agent.get_protocol("NonExistent")
        assert p is None

    def test_get_all_protocols(self):
        protocols = self.agent.get_all_protocols()
        assert len(protocols) >= 8
        names = [p.name for p in protocols]
        assert "Aave" in names
        assert "Uniswap" in names

    def test_collect_metrics(self):
        p = self.agent.get_protocol("Aave")
        metrics = self.agent.collect_metrics(p)
        assert metrics["protocol"] == "Aave"
        assert "tvl" in metrics
        assert "oracle_deviation" in metrics

    def test_case_insensitive(self):
        p = self.agent.get_protocol("aave")
        assert p is not None
        assert p.name == "Aave"
