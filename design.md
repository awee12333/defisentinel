# DeFiSentinel — UI/UX Design Document

**Version:** 1.0  
**Date:** 2026-05-22  
**Framework:** Next.js 14 + Tailwind CSS + shadcn/ui + Recharts  
**Domain:** DeFi protocol risk monitoring and analysis

---

## 1. Design Identity

### 1.1 Brand

- **Name:** DeFiSentinel
- **Icon:** Radar/sonar pulse over a yield symbol
- **Tagline:** *Guarding DeFi protocols before risks become losses*

### 1.2 Color Palette

```css
:root {
  /* Primary — Deep Purple */
  --primary: #7C3AED;           /* Violet — DeFi, innovation */
  --primary-hover: #8B5CF6;
  --primary-muted: #6D28D9;
  --primary-light: #EDE9FE;

  /* Accent — Yield Gold */
  --accent: #F59E0B;            /* Amber — yield, opportunity */
  --accent-hover: #FBBF24;
  --accent-muted: #D97706;

  /* Semantic — Protocol Health */
  --healthy: #059669;           /* Green — protocol healthy */
  --healthy-bg: #D1FAE5;
  --caution: #D97706;           /* Amber — approaching thresholds */
  --caution-bg: #FEF3C7;
  --danger: #DC2626;            /* Red — protocol at risk */
  --danger-bg: #FEE2E2;
  --degraded: #6B7280;          /* Gray — data unavailable */
  --degraded-bg: #F3F4F6;

  /* Background */
  --bg-primary: #0F172A;
  --bg-secondary: #1E293B;
  --bg-tertiary: #334155;
  --text-primary: #F8FAFC;
  --text-secondary: #94A3B8;
  --text-muted: #64748B;

  /* Protocol Colors */
  --aave: #B6509E;
  --compound: #00D395;
  --uniswap: #FF007A;
  --maker: #1AAB9B;
  --curve: #FF6B6B;
  --lido: #00A3FF;
}
```

---

## 2. Layout Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  📡 DeFiSentinel           Protocols: 24  ⚠️ 3 alerts  ⚙️  │
├────────────┬─────────────────────────────────────────────────┤
│            │                                                 │
│ 📊 Overview│  Page Content Area                              │
│            │                                                 │
│ 🏛️ Protocols│                                                │
│            │                                                 │
│ ⚠️ Risk     │                                                 │
│            │                                                 │
│ 📈 Scenarios│                                                │
│            │                                                 │
│ 🔔 Alerts  │                                                 │
│            │                                                 │
│ 📋 Reports │                                                 │
│            │                                                 │
│ ⚙️ Settings│                                                 │
├────────────┴─────────────────────────────────────────────────┤
│  Total TVL: $48.2B · Avg Health: 87/100 · Last update: 30s  │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. Page Designs

### 3.1 Dashboard Overview (`/`)

```
┌──────────────────────────────────────────────────────────────┐
│  📊 DeFi Overview                           Last 24 hours ▼ │
├────────┬────────┬────────┬────────┬──────────────────────────┤
│Total   │ Protocols│ Alerts│ Health │                          │
│ TVL    │ Monitored│ Active│ Score  │  Protocol Health         │
│$48.2B  │   24    │   3   │  87    │  ┌─────────────────┐    │
│ ↑ 2.1% │         │ ⚠️    │ /100   │  │ 🟢 Healthy: 18  │    │
│        │         │        │        │  │ 🟡 Caution:  3  │    │
│        │         │        │        │  │ 🔴 Danger:   1  │    │
│        │         │        │        │  │ ⚪ Unknown:   2  │    │
├────────┴────────┴────────┴────────┤  └─────────────────┘    │
│                                    │                          │
│  TVL Trend (7 days)                │  Top Protocols by TVL   │
│  ┌────────────────────────────┐    │  ┌─────────────────┐    │
│  │         ╭──────╮           │    │  │ Lido    $14.2B  │    │
│  │    ╭───╯      ╰──╮        │    │  │ Aave    $12.4B  │    │
│  │ ──╯              ╰───     │    │  │ Maker    $8.1B  │    │
│  │ $45B  $46B  $47B  $48B    │    │  │ Compound $5.3B  │    │
│  └────────────────────────────┘    │  │ Uniswap  $4.8B  │    │
│                                    │  └─────────────────┘    │
├────────────────────────────────────┤                          │
│  Active Alerts                     │  Risk Distribution      │
│  ┌─────────────────────────────┐   │  ┌─────────────────┐    │
│  │ 🔴 Compound: Utilization    │   │  │ Market:    72   │    │
│  │    92% — approaching max    │   │  │ Liquidity: 85   │    │
│  │    15 min ago               │   │  │ Oracle:    91   │    │
│  ├─────────────────────────────┤   │  │ Smart Ct:  88   │    │
│  │ 🟡 Aave: Large withdrawal   │   │  │ Governance:79   │    │
│  │    $45M single tx           │   │  └─────────────────┘    │
│  │    8 min ago                │   │                          │
│  └─────────────────────────────┘   │                          │
└────────────────────────────────────┴──────────────────────────┘
```

**Components:**
- `MetricCard` — TVL, protocol count, alerts, health score
- `TVLAreaChart` — 7-day TVL trend
- `ProtocolHealthDonut` — Health status distribution
- `AlertList` — Active alerts with protocol icon
- `RiskRadar` — 5-axis risk radar (market, liquidity, oracle, smart contract, governance)

---

### 3.2 Protocols (`/protocols`)

```
┌──────────────────────────────────────────────────────────────┐
│  🏛️ Monitored Protocols                [Add Protocol]       │
├──────────────────────────────────────────────────────────────┤
│  🔍 Search...    [Category ▼] [Health ▼] [Sort by TVL ▼]   │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────┐  ┌──────────────────┐                 │
│  │ 🟣 Aave v3       │  │ 🟢 Compound v3   │                 │
│  │ TVL: $12.4B      │  │ TVL: $5.3B       │                 │
│  │ Health: 92/100   │  │ Health: 68/100   │                 │
│  │ APY: 3.2%        │  │ APY: 4.8%        │                 │
│  │ Util: 72%        │  │ Util: 92% ⚠️     │                 │
│  │ Oracle: Chainlink│  │ Oracle: Chainlink│                 │
│  │ [View Details]   │  │ [View Details]   │                 │
│  └──────────────────┘  └──────────────────┘                 │
│                                                              │
│  ┌──────────────────┐  ┌──────────────────┐                 │
│  │ 🔴 Curve Finance │  │ 🟢 Uniswap v3    │                 │
│  │ TVL: $3.1B       │  │ TVL: $4.8B       │                 │
│  │ Health: 45/100   │  │ Health: 95/100   │                 │
│  │ APY: 8.2%        │  │ APY: 2.1%        │                 │
│  │ ⚠️ Governance    │  │ Util: N/A        │                 │
│  │   vote ongoing   │  │ Oracle: TWAP     │                 │
│  │ [View Details]   │  │ [View Details]   │                 │
│  └──────────────────┘  └──────────────────┘                 │
│                                                              │
│  ┌──────────────────┐  ┌──────────────────┐                 │
│  │ 🟢 Lido          │  │ 🟡 MakerDAO      │                 │
│  │ TVL: $14.2B      │  │ TVL: $8.1B       │                 │
│  │ Health: 97/100   │  │ Health: 78/100   │                 │
│  │ APY: 3.8%        │  │ Stability Fee:5% │                 │
│  │ Staked ETH: 4.2M │  │ DAI Supply: 5.2B │                 │
│  │ [View Details]   │  │ [View Details]   │                 │
│  └──────────────────┘  └──────────────────┘                 │
└──────────────────────────────────────────────────────────────┘
```

**Components:**
- `ProtocolCard` — TVL, health score, APY, utilization, oracle source
- `HealthScoreGauge` — Circular gauge 0-100 with color coding
- `ProtocolGrid` — Responsive grid of protocol cards
- `CategoryFilter` — Lending, DEX, Yield, Stablecoin, Liquid Staking

---

### 3.3 Risk Monitor (`/risk`)

```
┌──────────────────────────────────────────────────────────────┐
│  ⚠️ Risk Monitor                        Real-time · 30s poll│
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Risk Heatmap by Protocol × Category                        │
│  ┌──────────┬────────┬────────┬────────┬────────┬────────┐ │
│  │          │ Market │Liquidty│ Oracle │SmartCt │  Gov   │ │
│  ├──────────┼────────┼────────┼────────┼────────┼────────┤ │
│  │ Aave     │  🟢 85 │ 🟢 90  │ 🟢 95  │ 🟢 92  │ 🟢 88 │ │
│  │ Compound │  🟡 62 │ 🔴 45  │ 🟢 88  │ 🟢 90  │ 🟡 70 │ │
│  │ Curve    │ 🟡 55  │ 🟡 68  │ 🟡 72  │ 🟢 85  │ 🔴 35 │ │
│  │ Uniswap  │ 🟢 90  │ 🟢 N/A │ 🟢 95  │ 🟢 93  │ 🟢 91 │ │
│  │ Lido     │ 🟢 92  │ 🟢 N/A │ 🟢 97  │ 🟢 96  │ 🟢 94 │ │
│  │ Maker    │ 🟡 68  │ 🟢 82  │ 🟢 89  │ 🟢 91  │ 🟡 72 │ │
│  └──────────┴────────┴────────┴────────┴────────┴────────┘ │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Risk Trend — Compound (7 days)                       │   │
│  │  100│                                                 │   │
│  │   80│    ╭──╮                    ╭────                │   │
│  │   60│────╯  ╰────────────────────╯                   │   │
│  │   40│                                                 │   │
│  │   20│                                                 │   │
│  │     └────────────────────────────────────             │   │
│  │      Mon  Tue  Wed  Thu  Fri  Sat  Sun               │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

**Components:**
- `RiskHeatmap` — Grid of protocol × risk category with color coding
- `RiskTrendChart` — Line chart showing risk score over time
- `RiskAxisLabel` — Category labels with tooltips explaining each axis
- `ProtocolRiskCard` — Expandable detail for single protocol

---

### 3.4 Scenario Analysis (`/scenarios`)

```
┌──────────────────────────────────────────────────────────────┐
│  📈 Market Scenario Analysis                                 │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  What if ETH drops 30%?                                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                                                      │   │
│  │  Impact by Protocol                                  │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │ Aave:     Liquidations: $2.1B  Risk: +15    │    │   │
│  │  │ Compound: Liquidations: $890M  Risk: +22    │    │   │
│  │  │ Maker:    Liquidations: $1.4B  Risk: +18    │    │   │
│  │  │ Lido:     Slashing risk: LOW   Risk: +3     │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │                                                      │   │
│  │  Cascade Risk: MODERATE                              │   │
│  │  "Compound's high utilization (92%) creates          │   │
│  │   liquidation spiral risk if oracle updates lag"     │   │
│  │                                                      │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  Custom Scenario Builder                                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ ETH Price Change: [====●==========]  -30%            │   │
│  │ BTC Price Change: [=======●=======]  -20%            │   │
│  │ Gas Price Spike:  [=========●=====]  +200%           │   │
│  │ Stablecoin Depeg: [●===============]  -5%            │   │
│  │                                                      │   │
│  │ [Run Scenario]                                        │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

**Components:**
- `ScenarioPreset` — Pre-built scenarios (ETH crash, stablecoin depeg, etc.)
- `ScenarioBuilder` — Custom parameter sliders
- `ImpactTable` — Protocol-by-protocol impact analysis
- `CascadeRiskIndicator` — Cross-protocol contagion risk

---

### 3.5 Alerts (`/alerts`)

```
┌──────────────────────────────────────────────────────────────┐
│  🔔 Alerts                    [Severity ▼] [Protocol ▼]     │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 🟡 CAUTION — Compound v3                             │   │
│  │ Utilization: 92% (threshold: 90%)                     │   │
│  │ Triggered: 15 min ago                                 │   │
│  │ Agent Finding: "Borrow capacity nearing limit.        │   │
│  │   Large withdrawals may fail. Recommend monitoring    │   │
│  │   top 10 depositors for exit signals."                │   │
│  │ [Acknowledge] [View Protocol] [Mute 1h]               │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 🟡 CAUTION — Aave v3                                 │   │
│  │ Large withdrawal: $45M single transaction             │   │
│  │ Triggered: 8 min ago                                  │   │
│  │ Agent Finding: "Whale withdrawal reduces protocol     │   │
│  │   liquidity buffer. No immediate risk but monitor     │   │
│  │   for follow-up withdrawals."                         │   │
│  │ [Acknowledge] [View Protocol] [Mute 1h]               │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

### 3.6 Settings (`/settings`)

```
┌──────────────────────────────────────────────────────────────┐
│  ⚙️ Settings                                                 │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Risk Thresholds                                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Health Score Danger     [======●====]  40            │   │
│  │ Health Score Caution    [========●==]  70            │   │
│  │ Utilization Warning     [=======●===]  90%           │   │
│  │ Large Tx Threshold      [====●======]  $10M          │   │
│  │ APY Anomaly Multiplier  [===●=======]  3x            │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  Monitored Protocols                                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ ✅ Aave v3         Category: Lending                  │   │
│  │ ✅ Compound v3     Category: Lending                  │   │
│  │ ✅ Uniswap v3      Category: DEX                      │   │
│  │ ✅ Curve Finance   Category: DEX                      │   │
│  │ ✅ Lido            Category: Liquid Staking           │   │
│  │ ✅ MakerDAO        Category: Stablecoin               │   │
│  │ [+ Add Protocol]                                      │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  MiMo API Configuration                                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ API Key:  ••••••••••••mimo                             │   │
│  │ Model:    mimo-v2.5 (monitor)  mimo-100t (scenario)  │   │
│  │ Budget:   3,000,000 tokens/day                        │   │
│  │ Polling:  30 seconds                                  │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## 4. Component Library

| Component | Description | Used In |
|-----------|-------------|---------|
| `ProtocolCard` | TVL, health, APY, utilization | Protocols, Dashboard |
| `TVLAreaChart` | Area chart of TVL over time | Dashboard |
| `HealthGauge` | Circular gauge 0-100 | Protocols, Risk |
| `RiskHeatmap` | Protocol × category grid | Risk Monitor |
| `RiskTrendLine` | Line chart of risk over time | Risk Monitor |
| `ScenarioBuilder` | Custom parameter sliders | Scenarios |
| `ImpactTable` | Protocol impact analysis | Scenarios |
| `AlertCard` | Alert with agent finding | Alerts |
| `APYComparator` | Bar chart comparing APYs | Dashboard |
| `UtilizationBar` | Horizontal bar for utilization % | Protocols |

---

## 5. Data Visualization

| Chart | Library | Use Case |
|-------|---------|----------|
| TVL Area Chart | Recharts | Total TVL trend over time |
| Health Donut | Recharts (Pie) | Protocol health distribution |
| Risk Heatmap | Custom SVG | Risk by protocol × category |
| APY Comparison | Recharts (Bar) | APY across protocols |
| Utilization Gauge | Recharts (RadialBar) | Utilization % per protocol |
| Scenario Impact | Recharts (Bar) | Liquidation impact by protocol |

---

## 6. Responsive Design

| Breakpoint | Layout | Sidebar |
|------------|--------|---------|
| < 768px | Single column, stacked | Bottom tab bar |
| 768-1024px | Two column grid | Collapsed icon-only |
| > 1024px | Full dashboard | Expanded with labels |

---

## 7. Accessibility

- **Contrast:** WCAG AA compliant
- **Color-blind safe:** Health uses icons + numbers, not just color
- **Keyboard:** Full tab navigation
- **Screen reader:** Chart data available as text tables

---

## 8. Animation & Transitions

| Element | Animation | Duration |
|---------|-----------|----------|
| TVL counter | Number animation | 500ms |
| Health gauge fill | Stroke-dasharray transition | 800ms ease-out |
| Risk heatmap cell | Color crossfade | 300ms |
| Alert card enter | Slide in from right | 250ms |
| Scenario result | Fade in | 400ms |

---

## 9. Implementation Notes

```
Frontend:
├── Next.js 14 (App Router)
├── Tailwind CSS 3.4
├── shadcn/ui + Recharts
├── Zustand (state)
├── TanStack Query (data fetching, 30s polling)
└── WebSocket (critical alerts)

API:
├── FastAPI (backend)
├── REST for protocols, risk, scenarios
├── SQLite for token tracking
└── CoinGecko/DeFiLlama API for TVL data
```

---

*Design document generated for DeFiSentinel — MiMo 100T Grant Application*


---

## Frontend Design (React/Next.js)

### Color Palette
- **Background**: `slate-950` (#020617) → `slate-900` (#0f172a)
- **Surface**: `slate-800` (#1e293b)
- **Border**: `slate-700` (#334155)
- **Text Primary**: `slate-50` (#f8fafc)
- **Text Secondary**: `slate-400` (#94a3b8)
- **Accent**: `emerald-500` (#10b981)
- **Accent Hover**: `emerald-400`
- **Success**: `green-500` (#22c55e)
- **Warning**: `amber-500` (#f59e0b)
- **Error**: `red-500` (#ef4444)

### Typography
- **Headings**: Inter (700, 600)
- **Body**: Inter (400)
- **Monospace**: JetBrains Mono (code, addresses, hashes)

### Layout
- **Sidebar**: 256px fixed, collapsible on mobile
- **Header**: 64px, sticky, contains search + notifications
- **Content**: fluid, max-w-7xl centered
- **Cards**: rounded-xl, border slate-700, shadow-lg

### Component Library (shadcn/ui)
- Button, Card, Table, Badge, Dialog, Tooltip
- Chart (Recharts wrapper), DataTable (TanStack Table)
- Toast notifications, Command palette (⌘K)

### Responsive Breakpoints
- Mobile: < 768px (sidebar hidden, stack layout)
- Tablet: 768-1024px (sidebar collapsed)
- Desktop: > 1024px (full layout)

### Real-time Updates
- WebSocket connection for live data feeds
- Optimistic UI updates
- Skeleton loading states
- Auto-reconnect with exponential backoff

