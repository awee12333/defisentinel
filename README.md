# 🛡️ DeFiSentinel

**Real-time multi-factor risk intelligence for DeFi.**

Multi-agent monitoring system that continuously assesses protocol risks across smart contract, liquidity, and market dimensions. Powered by MiMo API.

[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)]()
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)]()
[![Next.js](https://img.shields.io/badge/frontend-Next.js%2014-black)]()
[![License](https://img.shields.io/badge/license-Apache%202.0-green)]()

---

## Architecture

```
Protocol Data → [Agent 1: DataCollector] → [Agent 2: SmartContractAnalyzer] ─┐
                  (Deterministic)          [Agent 3: LiquidityAnalyzer]      ├→ [Agent 5: RiskScorer] → [Agent 6: AlertGenerator]
                                           [Agent 4: MarketAnalyzer]         ─┘   (Deterministic)        (LLM: mimo-v2.5)
                                            (LLM: parallel)
```

| Agent | Type | Model | Purpose |
|-------|------|-------|---------|
| Data Collector | Deterministic | — | Gather on-chain metrics, TVL, oracle data |
| Smart Contract Analyzer | LLM | mimo-v2.5 | Assess upgrade risks, access control, flash loan surfaces |
| Liquidity Analyzer | LLM | mimo-v2.5 | Evaluate TVL concentration, depeg risk, withdrawal pressure |
| Market Analyzer | LLM | mimo-v2.5pro | Deep analysis of contagion, correlation, regulatory risk |
| Risk Scorer | Deterministic | — | Weighted aggregation with category multipliers |
| Alert Generator | LLM | mimo-v2.5 | Generate actionable alerts for high-risk findings |

**Parallel execution:** Agents 2, 3, 4 run simultaneously via `asyncio.gather()`.

**Daily token target:** ~8,000,000 tokens/day

---

## Quick Start

### Backend

```bash
git clone https://github.com/awee12333/defisentinel.git
cd defisentinel
uv venv .venv && source .venv/bin/activate
uv pip install -e ".[dev]"

# Configure
export MIMO_API_KEY="your-key"
export MIMO_BASE_URL="https://api.xiaomimimo.com/v1"

# Run risk scan
defisentinel scan Aave

# List protocols
defisentinel protocols

# Token usage
defisentinel tokens

# Start API
uvicorn defisentinel.api.app:app --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000
```

---

## Frontend (React/Next.js)

Dark-themed dashboard with real-time risk monitoring:

- **Dashboard** — Risk heatmap, stat cards, recent alerts
- **Protocols** — Table with TVL, risk scores, severity badges
- **Alerts** — Live feed with filtering by severity
- **Settings** — Threshold configuration

Tech: Next.js 14, TypeScript, Tailwind CSS, Recharts, WebSocket

---

## API Endpoints

```
GET  /api/status              # System health
GET  /api/protocols           # List monitored protocols
GET  /api/assessments         # Recent risk assessments
GET  /api/assessments/{name}  # Protocol-specific assessment
GET  /api/alerts              # Alert history
GET  /api/tokens              # Token usage stats
WS   /ws/alerts               # Real-time alert stream
```

---

## Testing

```bash
pytest -v
```

---

## Token Consumption

| Agent | Calls/Day | Tokens/Call | Daily Total |
|-------|-----------|-------------|-------------|
| Smart Contract Analyzer | 800 | ~1,500 | 1,200,000 |
| Liquidity Analyzer | 800 | ~1,200 | 960,000 |
| Market Analyzer | 800 | ~2,600 | 2,080,000 |
| Alert Generator | 400 | ~1,000 | 400,000 |
| **Total** | | | **~8M tokens/day** |

---

## License

Apache 2.0
