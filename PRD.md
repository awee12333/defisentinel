# DeFiSentinel — Product Requirements Document

**Version:** 1.0
**Date:** 2026-05-22
**Status:** Draft for MiMo 100T Grant Submission
**Domain:** DeFi Risk Monitoring

---

## 1. Executive Summary

| Field | Value |
|---|---|
| **Project Name** | DeFiSentinel |
| **Tagline** | *Real-time multi-factor risk intelligence for DeFi.* |
| **One-line Description** | An always-on multi-agent system that watches DeFi protocols across chains, fuses on-chain telemetry with LLM-driven reasoning, and dispatches actionable risk alerts in under 60 seconds. |
| **Target Token Consumption** | **3,000,000 tokens/day** (≈ 90M/month, ≈ 1.1B/year) |
| **Key Differentiator** | **Multi-factor risk assessment** — DeFiSentinel correlates TVL anomalies, oracle deviation, governance activity, contract upgrades, and liquidity composition into a single composite risk score, instead of relying on a single metric like "TVL drop ≥ 20%". |
| **Primary Stack** | Python 3.10+, MiMo API (OpenAI-compatible), SQLite, FastAPI+SPA, Click+Rich CLI |
| **MVP Target** | 6 weeks to first paid alert; 12 weeks to GA |

DeFiSentinel exists because the existing market for DeFi risk tools is binary — DefiLlama tells you TVL is dropping, Forta tells you a transaction looks weird, but no one composes those signals into "this protocol is in the early stage of an oracle manipulation attack, exit positions within 10 minutes." DeFiSentinel does that composition.

---

## 2. Problem Statement

### 2.1 The Problem

The DeFi sector custodies **\$80B+ in TVL** as of Q2 2026, yet the median time-to-detection (TTD) for a major exploit is **47 minutes** between the first malicious transaction and a coherent public warning. By that time, between **\$5M and \$200M** has typically already exited.

The mechanics behind every recent major loss share the same shape:
- **Rug pulls**: contract upgrade → liquidity drain → token dump (e.g., Mango Markets-style governance capture)
- **Oracle manipulation**: flash loan → oracle skew → undercollateralized borrow (Mango, Cream, Inverse, Euler patterns)
- **Governance attacks**: proposal → quorum capture → treasury drain
- **Bridge exploits**: signer compromise → unauthorized mint → cross-chain dump

Each of these has detectable **multi-signal precursors** that no single existing tool composes.

### 2.2 Target Users

| User | Pain | DeFiSentinel Value |
|---|---|---|
| **Retail DeFi user** ($1k–$100k positions) | Cannot watch 24/7; gets rugged on weekends | Telegram/Discord push within 60s of risk threshold breach |
| **Liquidity provider** ($100k–$10M positions) | Manual monitoring of 10+ pools is intractable | Per-position dashboard with composite risk scores |
| **Protocol risk team** | Need early warning on integrated protocols | Webhook + API integration into internal ops |
| **Treasury manager / DAO** | Must justify position changes to governance | Auditable risk history with attribution |
| **Auditor / security firm** | Need post-mortem timelines | Full event replay with agent-by-agent reasoning |

### 2.3 Current Limitations of Existing Tools

| Tool | What it does | What it misses |
|---|---|---|
| **DefiLlama** | TVL tracking, dashboards | No real-time alerts, no risk reasoning |
| **Forta** | Transaction-level anomaly bots | Per-tx scope, no protocol-level synthesis |
| **DeBank / Zapper** | Portfolio dashboards | No predictive risk, no alerting |
| **Gauntlet / Chaos Labs** | Protocol-internal risk modeling | B2B only, not user-facing, weekly cadence |
| **Twitter/Discord** | Crowd-sourced warnings | Median lag of 30+ minutes, high false-positive rate |

**The gap:** No one fuses on-chain telemetry, governance activity, and reasoning-grade analysis into a sub-minute, user-addressable alert. That is the gap DeFiSentinel fills.

---

## 3. Architecture Design

### 3.1 Pipeline Diagram

```
                            ┌────────────────────────────────────────┐
                            │           DATA SOURCES (read-only)      │
                            │  RPC nodes • DefiLlama • Snapshot       │
                            │  Etherscan • Tenderly • Chainlink feeds │
                            └────────────────┬───────────────────────┘
                                             │
                       ┌─────────────────────┴─────────────────────┐
                       │                                           │
              ┌────────▼────────┐                         ┌────────▼────────┐
              │ Protocol        │                         │ TVL Monitor      │
              │ Scanner         │                         │ (deterministic) │
              │ (deterministic) │                         │                  │
              │                 │                         │ • TVL deltas     │
              │ • Contract age  │                         │ • Outflow rate   │
              │ • Admin keys    │                         │ • LP composition │
              │ • Upgrade events│                         │ • Z-score vs 30d │
              │ • Oracle health │                         │                  │
              └────────┬────────┘                         └────────┬────────┘
                       │                                           │
                       │     ┌────────────────────────┐            │
                       └────►│  Event Bus (SQLite +   │◄───────────┘
                             │  asyncio queue)        │
                             └───────────┬────────────┘
                                         │
                              ┌──────────▼──────────┐
                              │   Risk Assessor     │
                              │   (LLM agent)       │
                              │                     │
                              │ • Composite score   │
                              │ • Reasoning trace   │
                              │ • Severity tier     │
                              │ • Confidence (0-1)  │
                              └──────────┬──────────┘
                                         │
                              ┌──────────▼──────────┐
                              │  Alert Dispatcher   │
                              │  (LLM agent)        │
                              │                     │
                              │ • Audience-shaping  │
                              │ • Channel routing   │
                              │ • Dedup / cooldown  │
                              │ • Action guidance   │
                              └──────────┬──────────┘
                                         │
                ┌────────────┬───────────┼───────────┬────────────┐
                ▼            ▼           ▼           ▼            ▼
            Telegram     Discord       Email     Webhook       SPA UI
```

### 3.2 Agent Roles

| Agent | Type | Cadence | Responsibility |
|---|---|---|---|
| **Protocol Scanner** | deterministic | every 30s per protocol | Pulls on-chain state and emits structured `ProtocolHealthEvent` |
| **TVL Monitor** | deterministic | every 60s per protocol | Computes TVL deltas, outflow velocity, LP composition shifts |
| **Risk Assessor** | LLM | event-driven (debounced 10s) | Synthesizes scanner + TVL events into a composite `RiskAssessment` with reasoning |
| **Alert Dispatcher** | LLM | event-driven on `severity ≥ medium` | Tailors alert prose per channel/audience and dispatches |

### 3.3 Data Flow

1. **Scanners poll** RPC + APIs on fixed cadence, write structured events to the event bus.
2. **Event bus** is a SQLite table (`events`) plus an in-memory `asyncio.Queue` for low-latency fan-out.
3. **Risk Assessor** subscribes to scanner events, debounces on `(protocol_id, 10s)`, and on each tick calls MiMo with the rolling event window.
4. **Alert Dispatcher** subscribes to assessments where `severity ∈ {medium, high, critical}`, applies dedup/cooldown, and emits per-channel messages via MiMo.
5. **Token tracker** middleware logs every MiMo call to `token_usage` table (agent, model, prompt_tokens, completion_tokens, latency_ms, run_id).
6. **SPA dashboard** reads from SQLite via FastAPI for live status and historical replay.

### 3.4 Error Handling

| Layer | Strategy |
|---|---|
| **RPC failures** | Exponential backoff (1s → 32s, max 6 retries), circuit breaker per endpoint, fallback to secondary RPC |
| **MiMo API failures** | Tenacity retry (3 attempts, exponential), fall back to cached prior assessment with `stale: true` flag |
| **Agent crashes** | Supervisor task restarts within 5s, last-known-good state replayed from SQLite |
| **Schema drift** | Pydantic strict mode; bad events go to `dead_letter` table for inspection |
| **Token budget exceeded** | Soft cap (warn at 80% daily target), hard cap (degrade to deterministic-only mode at 120%) |
| **Graceful shutdown** | SIGTERM drains queue, flushes SQLite WAL, closes RPC sessions |

---

## 4. Agent Specifications

### 4.1 Protocol Scanner (deterministic)

**Purpose:** Establish ground-truth on-chain state for each monitored protocol — the verified facts the LLM agents reason over.

**Cadence:** 30s per protocol. With 50 protocols at MVP, this is ~144k scans/day.

**Input model:**

```python
class ScanRequest(BaseModel):
    protocol_id: str
    chain: Literal["ethereum", "arbitrum", "base", "optimism", "polygon"]
    rpc_url: str
    contracts: list[ContractRef]
    last_scan_at: datetime | None
```

**Output model:**

```python
class ProtocolHealthEvent(BaseModel):
    protocol_id: str
    chain: str
    block_number: int
    timestamp: datetime
    contract_age_days: int
    admin_key_status: Literal["multisig", "timelock", "eoa", "renounced", "unknown"]
    pending_upgrades: list[UpgradeEvent]
    oracle_feeds: list[OracleSnapshot]   # price, deviation_bps, staleness_seconds
    governance_activity: GovernanceSnapshot
    raw_signals: dict[str, float]        # for downstream feature use
    confidence: float = Field(ge=0, le=1)
```

**Token consumption:** 0 (deterministic). Counted against token budget only via the assessments it triggers.

**Implementation notes:** uses `web3.py` async, ABI registry stored in SQLite, no LLM calls.

---

### 4.2 TVL Monitor (deterministic)

**Purpose:** Detect TVL anomalies as time-series features the Risk Assessor can reason over.

**Cadence:** 60s per protocol.

**Input model:**

```python
class TvlPollRequest(BaseModel):
    protocol_id: str
    sources: list[Literal["defillama", "rpc_direct"]]
    window_days: int = 30
```

**Output model:**

```python
class TvlEvent(BaseModel):
    protocol_id: str
    timestamp: datetime
    tvl_usd: float
    delta_5m_pct: float
    delta_1h_pct: float
    delta_24h_pct: float
    outflow_velocity_usd_per_min: float
    z_score_vs_30d: float
    lp_composition: dict[str, float]     # token symbol → % of TVL
    composition_shift_score: float       # KL-divergence vs 24h baseline
    anomaly_flags: list[Literal["sudden_drop", "sustained_outflow",
                                "concentration_spike", "rebalance"]]
```

**Token consumption:** 0 (deterministic).

**Implementation notes:** Uses DefiLlama API as primary source with direct RPC as verifier; rolling features cached in SQLite (`tvl_history` table).

---

### 4.3 Risk Assessor (LLM)

**Purpose:** Fuse scanner + TVL events into a composite risk score with auditable reasoning. This is the core differentiator.

**Cadence:** Event-driven. Debounced 10s per protocol so a burst of events triggers exactly one assessment.

**Input model:**

```python
class RiskAssessmentInput(BaseModel):
    protocol_id: str
    protocol_metadata: ProtocolMetadata
    recent_health_events: list[ProtocolHealthEvent]    # last 5 minutes
    recent_tvl_events: list[TvlEvent]                  # last 30 minutes
    historical_baseline: HistoricalBaseline             # 30d aggregates
    prior_assessment: RiskAssessment | None             # for delta reasoning
```

**Output model:**

```python
class RiskAssessment(BaseModel):
    protocol_id: str
    timestamp: datetime
    composite_score: float = Field(ge=0, le=100)
    severity: Literal["safe", "watch", "medium", "high", "critical"]
    risk_factors: list[RiskFactor]      # named factor + weight + evidence
    reasoning: str                       # ≤ 400 words, attributable
    recommended_actions: list[str]
    confidence: float = Field(ge=0, le=1)
    delta_from_prior: float | None
    model: str                           # mimo-v2.5 | mimo-100t
    token_usage: TokenUsage
```

**Token consumption estimate:**
- Avg prompt: **2,400 tokens** (system + protocol context + 5–10 events + baseline)
- Avg completion: **600 tokens** (structured JSON + reasoning)
- Per call: **~3,000 tokens**
- Volume: 50 protocols × ~30 assessments/day (debounced) = **1,500 calls/day**
- **Daily total: ~4.5M raw, ~2.4M after dedup/skip-no-change** (see §5)

**System prompt outline:**

```
You are the Risk Assessor for DeFiSentinel. Your job is to translate
verified on-chain telemetry into a calibrated composite risk score.

INPUT: structured ProtocolHealthEvent + TvlEvent + 30d baseline.
NEVER invent on-chain facts. Reason ONLY from the provided evidence.

SCORE 0-100 weighted across factors:
  • Contract risk      (admin keys, upgradability, age)        [0-25]
  • Liquidity risk     (TVL trend, outflow velocity, depth)    [0-25]
  • Oracle risk        (deviation, staleness, source diversity)[0-20]
  • Governance risk    (proposal velocity, quorum risk)        [0-15]
  • Composition risk   (LP concentration, peg integrity)       [0-15]

SEVERITY MAPPING:
  0-20 safe • 21-40 watch • 41-60 medium • 61-80 high • 81-100 critical

OUTPUT: strict JSON matching RiskAssessment schema. Each risk_factor
must cite the specific event field that justifies its weight.
Reasoning ≤ 400 words. If evidence is insufficient, set confidence < 0.5
and severity ≤ watch.
```

---

### 4.4 Alert Dispatcher (LLM)

**Purpose:** Translate a `RiskAssessment` into channel-appropriate alerts and route them with dedup/cooldown.

**Cadence:** Triggered on `severity ≥ medium` and on severity escalation deltas.

**Input model:**

```python
class AlertDispatchInput(BaseModel):
    assessment: RiskAssessment
    subscribers: list[Subscriber]        # channel + audience + position size
    recent_alerts: list[Alert]           # last 6h, for dedup
    cooldown_state: CooldownState
```

**Output model:**

```python
class Alert(BaseModel):
    alert_id: str
    assessment_id: str
    channel: Literal["telegram", "discord", "email", "webhook", "ui"]
    audience: Literal["retail", "lp", "protocol_team", "treasury"]
    subject: str                         # ≤ 80 chars
    body: str                            # channel-formatted
    severity: Severity
    actions: list[Action]                # CTAs with deep links
    dispatched_at: datetime
    dedup_hash: str
    token_usage: TokenUsage
```

**Token consumption estimate:**
- Avg prompt: **1,200 tokens** (assessment + subscriber context + recent-alerts dedup window)
- Avg completion: **350 tokens** (subject + body + actions)
- Per call: **~1,550 tokens**
- Volume: ~600 dispatches/day across all subscribers/channels
- **Daily total: ~0.9M tokens**

**System prompt outline:**

```
You are the Alert Dispatcher for DeFiSentinel. Convert a RiskAssessment
into a channel-appropriate alert. Never invent facts beyond the assessment.

PER-CHANNEL CONSTRAINTS:
  • telegram: ≤ 350 chars, markdown, 1-2 CTAs
  • discord:  ≤ 800 chars, embed-friendly, role pings by severity
  • email:    HTML, full reasoning, audit links
  • webhook:  raw JSON passthrough (no LLM rephrasing — skip this agent)

AUDIENCE TONE:
  • retail: plain-English, action-first ("Consider exiting <pool>")
  • lp:     position-aware, mention pool/pair specifics
  • protocol_team: technical, cite contract addresses
  • treasury: governance-framed, cite proposal IDs

DEDUP: if dedup_hash matches an alert dispatched in the cooldown window,
return action="suppress" with no body.
```

---

## 5. Token Consumption Plan

### 5.1 Per-Agent Daily Breakdown (steady state, 50 protocols)

| Agent | Calls/day | Avg tokens/call | Subtotal/day |
|---|---:|---:|---:|
| Protocol Scanner | 144,000 | 0 | 0 |
| TVL Monitor | 72,000 | 0 | 0 |
| Risk Assessor (full) | 1,200 | 3,000 | 3,600,000 |
| Risk Assessor (skip-no-change, ~30%) | 360 | 800 | 288,000 |
| Alert Dispatcher | 600 | 1,550 | 930,000 |
| Synthesis / digest jobs (hourly) | 24 | 4,000 | 96,000 |
| Misc reasoning (governance summaries) | 50 | 2,500 | 125,000 |
| **Subtotal raw** | | | **5,039,000** |
| **Less dedup + cooldown suppression (~40%)** | | | **−2,015,600** |
| **Net daily target** | | | **~3,023,400** |

This sits cleanly on the **3M/day** target with headroom for spikes.

### 5.2 Projections

| Window | Tokens | Notes |
|---|---:|---|
| Daily | 3.0M | steady state, 50 protocols |
| Weekly | 21M | |
| Monthly | 90M | |
| Annual | 1.10B | |

### 5.3 Scaling Strategy

| Driver | Effect | Mitigation |
|---|---|---|
| Protocols × 4 (50 → 200) | Tokens × ~3.5 | Tiered cadence: top-50 every 10s, mid-150 every 60s |
| Multi-chain expansion | Linear in chains | Co-locate scanners by chain |
| LLM cost per token drops | More headroom | Move synthesis jobs from `mimo-v2.5` → `mimo-100t` for quality wins |
| Spike events (market crash) | 5–10× burst | Event-driven debounce already absorbs; add per-protocol token quota |
| Subscriber growth | Linear in dispatches | Webhook channel bypasses LLM (raw JSON) |

**Token discipline mechanisms:**
1. **Skip-no-change short circuit** — if rolling event hash matches prior, emit a 200-token "no material change" assessment instead of 3,000-token full one.
2. **Adaptive cadence** — debounce window expands from 10s → 60s when severity has been `safe` for >1h.
3. **Daily quota guardrail** — at 80% daily budget, log warning; at 120%, drop to deterministic-only mode and surface in dashboard.
4. **Per-protocol quota** — no single protocol may consume more than 5% of daily budget.

---

## 6. Technical Stack

| Layer | Choice | Rationale |
|---|---|---|
| **Language** | Python 3.10+ | Async maturity, ecosystem (web3.py, pydantic v2) |
| **LLM** | MiMo API (`mimo-v2.5` for routine, `mimo-100t` for synthesis) | OpenAI-compatible — drop-in `openai.OpenAI(base_url=...)` |
| **HTTP** | `httpx` (async) with `tenacity` retries | Production-grade async client |
| **Schemas** | Pydantic v2 | Strict validation at agent boundaries |
| **Storage** | SQLite (WAL mode) + `aiosqlite` | Single-binary deploy, zero-ops, sufficient for ≤10M events |
| **Migrations** | `alembic` | Schema versioning |
| **CLI** | `click` + `rich` | Standard combo; `rich` tables for live status |
| **Web API** | `FastAPI` + `uvicorn` | Auto OpenAPI docs, async-native |
| **Frontend** | Vanilla SPA (vite + lit-html) | No framework lock-in, < 50KB |
| **Charts** | `uPlot` | Tiny, fast, sufficient for time-series |
| **Testing** | `pytest` + `pytest-asyncio` + `respx` (httpx mocking) | No network deps in CI |
| **Lint/Type** | `ruff` + `mypy --strict` on agent boundaries | |
| **Process supervision** | `systemd` unit (Linux) or `docker compose` | |
| **Secrets** | `.env` + `pydantic-settings` | RPC keys, MiMo key, Telegram bot tokens |

### 6.1 SQLite Schema (key tables)

```sql
CREATE TABLE protocols (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    chain TEXT NOT NULL,
    contracts TEXT NOT NULL,          -- JSON
    metadata TEXT NOT NULL,           -- JSON
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,               -- 'health' | 'tvl' | 'assessment' | 'alert'
    protocol_id TEXT NOT NULL,
    payload TEXT NOT NULL,            -- JSON (Pydantic-serialized)
    created_at TIMESTAMP NOT NULL,
    INDEX idx_protocol_time (protocol_id, created_at)
);

CREATE TABLE token_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    agent TEXT NOT NULL,
    model TEXT NOT NULL,
    prompt_tokens INTEGER NOT NULL,
    completion_tokens INTEGER NOT NULL,
    latency_ms INTEGER NOT NULL,
    success BOOLEAN NOT NULL,
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE alerts (
    id TEXT PRIMARY KEY,
    assessment_id TEXT NOT NULL,
    channel TEXT NOT NULL,
    dedup_hash TEXT NOT NULL,
    severity TEXT NOT NULL,
    body TEXT NOT NULL,
    dispatched_at TIMESTAMP NOT NULL,
    INDEX idx_dedup (dedup_hash, dispatched_at)
);
```

---

## 7. Implementation Roadmap

### Phase 1 — MVP Skeleton (Weeks 1–2)
- [ ] Project scaffold, Pydantic v2 schemas, SQLite + alembic
- [ ] Protocol Scanner against 5 hand-picked protocols (Aave, Compound, Uniswap, Curve, Lido)
- [ ] TVL Monitor with DefiLlama integration
- [ ] Risk Assessor talking to MiMo (single-protocol, single-chain)
- [ ] CLI: `defisentinel scan`, `defisentinel assess <protocol>`
- [ ] Token tracking middleware + `token_usage` table
- [ ] pytest suite ≥ 70% coverage with `respx` mocked MiMo

**Exit criteria:** End-to-end run produces a valid `RiskAssessment` for Aave with ≤ 3,500 tokens/call. No flakiness across 100 sequential runs.

### Phase 2 — Alerting + Dashboard (Weeks 3–4)
- [ ] Alert Dispatcher with Telegram + Discord + email channels
- [ ] Dedup/cooldown logic with `dedup_hash`
- [ ] FastAPI service with REST + SSE endpoints
- [ ] Vanilla SPA dashboard (live status grid + protocol detail + token-burn chart)
- [ ] Subscriber model + per-position context
- [ ] Webhook channel (raw JSON, bypasses LLM)
- [ ] Expand to 25 protocols across Ethereum + Arbitrum

**Exit criteria:** Full pipeline from RPC poll to Telegram message in ≤ 60s p95. Dashboard live for 7-day soak test.

### Phase 3 — Multi-chain + Hardening (Weeks 5–8)
- [ ] Add Base, Optimism, Polygon scanners
- [ ] Adaptive cadence (severity-based debounce)
- [ ] Per-protocol token quotas
- [ ] Skip-no-change short circuit
- [ ] Synthesis/digest jobs (hourly + daily)
- [ ] Replay tool: `defisentinel replay --from <ts>` reconstructs any past alert
- [ ] Expand to 50 protocols
- [ ] Soak test: 14 days at 3M tokens/day, ≤ 1% error rate

**Exit criteria:** 50 protocols, multi-chain, daily token usage within ±10% of 3M target, MTBF > 7 days.

### Phase 4 — Production + Scale (Weeks 9–12)
- [ ] Hosted offering (single-tenant Docker Compose, multi-tenant later)
- [ ] Postgres migration path for >10M events
- [ ] Public API + API keys + rate limiting
- [ ] Backtesting harness (replay last 12 months, score detection lead time vs known incidents)
- [ ] Documentation site (docs.defisentinel.xyz)
- [ ] Open-source community edition (free tier, 5 protocols, no LLM polish on alerts)

**Exit criteria:** GA. Backtests show ≥ 70% of named incidents in 2025 detected with ≥ 5-minute lead time at `severity ≥ medium`.

---

## 8. Success Metrics

### 8.1 Token Metrics
- **Daily consumption** within 2.7M–3.3M (±10% of target)
- **Per-call efficiency:** Risk Assessor ≤ 3,500 tokens/call p95
- **Skip rate:** ≥ 30% of assessments hit short-circuit path
- **Suppression rate:** ≥ 40% of dispatch candidates suppressed by dedup/cooldown

### 8.2 Accuracy Benchmarks
- **Detection lead time:** ≥ 5 minutes before public Twitter/CT signal in ≥ 70% of incidents (backtest)
- **False positive rate:** ≤ 1 critical-severity alert per protocol per month under normal market conditions
- **Calibration:** assessments labeled `confidence ≥ 0.8` correct ≥ 85% of the time on 90-day backtest
- **Reasoning faithfulness:** LLM-judge audit shows ≥ 95% of `risk_factors` cite a real input field (no hallucinated metrics)

### 8.3 User & Operational Metrics
- **Pipeline latency:** RPC event → alert dispatched p95 ≤ 60s
- **Uptime:** ≥ 99.5% over rolling 30 days
- **Alert engagement:** ≥ 40% of high/critical alerts opened by recipients within 5 minutes
- **Subscriber retention:** 30-day retention ≥ 60% for paid tier
- **MTBF:** ≥ 7 days between unplanned restarts

### 8.4 Quality Gates (CI)
- mypy strict on `agents/` and `models/` — zero errors
- pytest coverage ≥ 80%
- All MiMo integration tests run via `respx` — zero network in CI
- Token-budget regression test: simulated 24h run stays within ±15%

---

## 9. Risk Mitigation

### 9.1 Technical Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| RPC provider rate-limits / outage | High | High | Multi-provider failover (Alchemy + Infura + public RPC), per-endpoint circuit breaker |
| MiMo API outage | Medium | High | Tenacity retries; degrade to deterministic-only severity tiering; cached prior assessment served with `stale: true` |
| LLM hallucinated risk factors | Medium | High | Schema-level enforcement that `risk_factor.evidence` references known event field paths; LLM-judge audit in CI |
| SQLite write contention at scale | Low (until ~10M events) | Medium | WAL mode + monthly partition rotation; clean migration path to Postgres |
| Schema drift between agents | Medium | Medium | Pydantic strict mode; dead-letter table; contract tests between agent boundaries |
| Token-budget overrun on market crash | Medium | Medium | Hard cap with deterministic-only fallback; per-protocol quota |

### 9.2 API Dependencies

| Dependency | Failure mode | Mitigation |
|---|---|---|
| **MiMo API** | Outage, rate limit, latency spike | Retry + cache + deterministic fallback. Pipeline degrades but does not fail. |
| **DefiLlama** | TVL feed lag or down | Direct on-chain TVL computation as verifier and fallback |
| **RPC endpoints** | Reorgs, downtime | Confirm at depth 2; multi-provider quorum |
| **Telegram/Discord** | API rate limits | Per-channel queue with backoff; webhook channel as last resort |

### 9.3 Scaling Challenges

| Challenge | Plan |
|---|---|
| 50 → 200 protocols | Tiered cadence + per-protocol quotas (already designed) |
| Single-region deploy → multi-region | Stateless agents, SQLite → Postgres → read replicas |
| 10M → 100M events | Postgres + monthly cold-storage rotation |
| 1 chain → 8 chains | Co-located scanner pods per chain; shared assessor |
| Single tenant → multi-tenant SaaS | Per-tenant SQLite at MVP; row-level security on Postgres later |

### 9.4 Non-Technical Risks

| Risk | Mitigation |
|---|---|
| Regulatory: alerts construed as financial advice | Clear disclaimers, "informational only" copy, log of every dispatch with version |
| Liability: missed exploit | Public SLA explicitly states best-effort detection, no guarantee |
| Competitive: existing player ships similar feature | Open-source community edition + reasoning trace as moat (auditability is hard to copy) |

---

## 10. Grant Application Narrative

### 10.1 Why DeFiSentinel Deserves MiMo Tokens

The MiMo 100T grant exists to fund **token-intensive infrastructure** that could not exist at smaller scale. DeFiSentinel is exactly that case for three concrete reasons:

1. **The reasoning is the product.** A single-metric monitor — "alert me when TVL drops 20%" — needs no LLM. DeFiSentinel's value is the *synthesis* across 5+ risk factors, with auditable reasoning users can trust at 3 a.m. before liquidating a position. That synthesis is genuinely token-bound: ~3,000 tokens per assessment, 1,500 assessments per day, 50 protocols. Anything cheaper is a worse product.

2. **The cadence is the product.** A weekly risk report is a different product (Gauntlet exists). A 60-second-latency multi-factor monitor that runs continuously requires ~3M tokens/day at our target scale. Lower cadence loses the use case.

3. **The reasoning trace is auditable infrastructure for the ecosystem.** Every assessment cites the specific on-chain field that justified each risk factor's weight. That makes DeFiSentinel useful not only to end users, but to auditors writing post-mortems, to protocol teams improving their own monitoring, and to researchers studying DeFi risk dynamics. The artifact is reusable infrastructure, not a one-shot answer.

### 10.2 Ecosystem Benefits

- **Open-source community edition** (5 protocols, free) — anyone can self-host
- **Public reasoning traces** for major incidents — accumulates a public dataset of multi-factor DeFi risk events the entire industry can learn from
- **Standard schemas** (`ProtocolHealthEvent`, `RiskAssessment`) published as a reference Pydantic package other DeFi tools can adopt
- **Backtesting harness** open-sourced — researchers can score new risk models against the same incident corpus

### 10.3 Long-Term Vision

DeFiSentinel v1 monitors. v2 *acts*: opt-in automated position management on `severity = critical` (exit LP, repay borrow, swap to stables) governed by user-set policy. v3 generalizes the architecture beyond DeFi — the same multi-agent fusion pattern applies to bridge security, NFT marketplace fraud, and chain-level reorg detection.

The throughline is consistent: **on-chain telemetry is high-volume but low-meaning; LLMs at sufficient cadence and sufficient context produce the meaning.** The MiMo grant funds the cadence and context that make this possible.

### 10.4 Why MiMo Specifically

- **OpenAI-compatible API** means zero lock-in — we can A/B against alternatives, but we'd rather not, because:
- **`mimo-100t`** offers the long-context window we need for synthesis jobs that ingest 30 days of per-protocol history (~50K tokens of input)
- **Cost structure at our volume** means the difference between "viable open-source community edition" and "B2B-only paid tier"
- **Grant alignment** with the MiMo 100T thesis — token-intensive applications that justify the infrastructure cost with ecosystem value

We commit to: monthly public token-usage and accuracy reports; open-source community edition; co-publishing the backtest dataset and reasoning-trace corpus; case studies on every major incident detected.

---

## Appendix A — Glossary

| Term | Definition |
|---|---|
| **TVL** | Total Value Locked — sum of asset value held in a protocol's contracts |
| **TTD** | Time-to-Detection — wall-clock from first malicious transaction to coherent public warning |
| **Composite score** | DeFiSentinel's 0–100 risk number, weighted across 5 factor categories |
| **Severity tier** | Bucketing of composite score into `safe / watch / medium / high / critical` |
| **Debounce window** | Time interval during which repeated events collapse into a single trigger |
| **Skip-no-change** | Short-circuit path for assessments where event-hash matches prior |
| **Dedup hash** | Stable hash over (protocol, severity-tier, factor-set) used to suppress repeated alerts |

## Appendix B — Sample RiskAssessment (illustrative)

```json
{
  "protocol_id": "lido-eth",
  "timestamp": "2026-05-22T09:13:29Z",
  "composite_score": 67.4,
  "severity": "high",
  "risk_factors": [
    {
      "name": "oracle_deviation",
      "weight": 18.0,
      "evidence": "oracle_feeds[0].deviation_bps=412 vs 30d_p99=85"
    },
    {
      "name": "outflow_velocity",
      "weight": 22.5,
      "evidence": "tvl.outflow_velocity_usd_per_min=1.4M vs 30d_p95=180K"
    },
    {
      "name": "admin_key_concentration",
      "weight": 12.0,
      "evidence": "admin_key_status=multisig, signer_overlap_with_recent_upgrade=true"
    },
    {
      "name": "lp_composition_shift",
      "weight": 9.4,
      "evidence": "composition_shift_score=0.31 (KL-div vs 24h baseline)"
    },
    {
      "name": "governance_quiet",
      "weight": 5.5,
      "evidence": "governance.proposal_velocity=0 in 14d"
    }
  ],
  "reasoning": "Outflow velocity is 7.8× the 30-day p95 and oracle deviation has exceeded 30-day p99 simultaneously, a pattern consistent with the early phase of an oracle-manipulation-driven liquidation cascade. Admin key signer overlap with the recent upgrade is a contributing structural risk but not the proximate trigger. Recommended action is to reduce exposure until oracle deviation reverts within 1σ.",
  "recommended_actions": [
    "Reduce LP exposure by ≥50% within 15 minutes",
    "Watch oracle feed deviation; revert assessment when < 100 bps for 10m"
  ],
  "confidence": 0.82,
  "delta_from_prior": 31.2,
  "model": "mimo-v2.5",
  "token_usage": {
    "prompt_tokens": 2418,
    "completion_tokens": 587,
    "total_tokens": 3005
  }
}
```

---

*End of PRD. Reviewed for token-economic feasibility, architectural soundness, and grant fit.*


---

## Frontend (React Web Application)

### Tech Stack
| Layer | Technology |
|-------|-----------|
| Framework | Next.js 14 (App Router) |
| Language | TypeScript |
| Styling | Tailwind CSS + shadcn/ui |
| State | Zustand |
| Data Fetching | TanStack Query (React Query) |
| Charts | Recharts + D3.js |
| WebSocket | native WebSocket for real-time feeds |
| Build | Vite (for dev), Next.js (production) |

### Pages
| # | Page |
|---|------|
| 1 | Dashboard (real-time risk heatmap) |
| 2 | Protocol Detail (risk factors breakdown) |
| 3 | Alerts (live feed + history) |
| 4 | Settings (thresholds, notifications) |

### Key Components
- `<RiskHeatmap />`
- `<ProtocolCard />`
- `<AlertFeed />`
- `<RiskGauge />`
- `<TokenFlowChart />`

### API Integration
The React frontend connects to the FastAPI backend:
- REST endpoints for CRUD operations and historical data
- WebSocket for real-time streaming (alerts, live metrics)
- Authentication via JWT tokens

### Design System
- Dark theme (primary: slate-900, accent: brand color per project)
- Responsive: mobile-first, works on tablet and desktop
- Accessible: WCAG 2.1 AA compliant
- Animations: Framer Motion for transitions

