import pytest
from click.testing import CliRunner
from defisentinel.cli import cli

class TestCLI:
    def setup_method(self):
        self.runner = CliRunner()

    def test_status(self):
        result = self.runner.invoke(cli, ["status"])
        assert result.exit_code == 0
        assert "DeFiSentinel" in result.output

    def test_protocols(self):
        result = self.runner.invoke(cli, ["protocols"])
        assert result.exit_code == 0
        assert "Aave" in result.output

    def test_tokens_empty(self):
        result = self.runner.invoke(cli, ["tokens"])
        assert result.exit_code == 0
