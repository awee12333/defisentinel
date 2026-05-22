from __future__ import annotations
import httpx
from ..models import Protocol

class DataCollectorAgent:
    """Deterministic agent: collects on-chain and off-chain data for protocols."""
    name = "data_collector"

    KNOWN_PROTOCOLS = [
        Protocol(name="Aave", chain="ethereum", tvl=12_500_000_000, category="lending"),
        Protocol(name="Uniswap", chain="ethereum", tvl=5_800_000_000, category="dex"),
        Protocol(name="Lido", chain="ethereum", tvl=15_200_000_000, category="staking"),
        Protocol(name="MakerDAO", chain="ethereum", tvl=8_100_000_000, category="lending"),
        Protocol(name="Curve", chain="ethereum", tvl=2_400_000_000, category="dex"),
        Protocol(name="Compound", chain="ethereum", tvl=2_100_000_000, category="lending"),
        Protocol(name="Stargate", chain="multichain", tvl=450_000_000, category="bridge"),
        Protocol(name="GMX", chain="arbitrum", tvl=520_000_000, category="perps"),
    ]

    def get_protocol(self, name: str) -> Protocol | None:
        for p in self.KNOWN_PROTOCOLS:
            if p.name.lower() == name.lower():
                return p
        return None

    def get_all_protocols(self) -> list[Protocol]:
        return list(self.KNOWN_PROTOCOLS)

    def collect_metrics(self, protocol: Protocol) -> dict:
        """Simulate collecting on-chain metrics for a protocol."""
        return {
            "protocol": protocol.name,
            "chain": protocol.chain,
            "tvl": protocol.tvl,
            "category": protocol.category,
            "tvl_change_24h": -2.3,  # simulated
            "unique_users_24h": 15420,
            "transaction_count_24h": 89500,
            "largest_tx_24h": 5_000_000,
            "oracle_deviation": 0.12,
            "governance_proposals_active": 3,
            "contract_upgrades_30d": 1,
        }
