export default function Dashboard() {
  return (
    <div className="space-y-6">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Risk Dashboard</h1>
        <span className="text-sm text-slate-400">Real-time monitoring</span>
      </header>

      {/* Risk Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard label="Protocols Monitored" value="8" color="emerald" />
        <StatCard label="Active Alerts" value="3" color="amber" />
        <StatCard label="Avg Risk Score" value="34.2" color="cyan" />
        <StatCard label="Tokens Today" value="2.4M" color="violet" />
      </div>

      {/* Risk Heatmap */}
      <div className="bg-slate-900 rounded-xl border border-slate-700 p-6">
        <h2 className="text-lg font-semibold mb-4">Protocol Risk Heatmap</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <RiskTile name="Aave" score={22} level="low" />
          <RiskTile name="Uniswap" score={18} level="low" />
          <RiskTile name="Lido" score={35} level="medium" />
          <RiskTile name="MakerDAO" score={28} level="low" />
          <RiskTile name="Curve" score={45} level="medium" />
          <RiskTile name="Compound" score={20} level="low" />
          <RiskTile name="Stargate" score={62} level="high" />
          <RiskTile name="GMX" score={38} level="medium" />
        </div>
      </div>

      {/* Recent Alerts */}
      <div className="bg-slate-900 rounded-xl border border-slate-700 p-6">
        <h2 className="text-lg font-semibold mb-4">Recent Alerts</h2>
        <div className="space-y-3">
          <AlertRow level="high" protocol="Stargate" title="TVL drop >15% in 24h — potential bridge exploit" time="2m ago" />
          <AlertRow level="medium" protocol="Curve" title="Oracle deviation exceeds threshold (0.5%)" time="18m ago" />
          <AlertRow level="medium" protocol="Lido" title="Governance proposal may affect stETH peg" time="1h ago" />
        </div>
      </div>
    </div>
  );
}

function StatCard({ label, value, color }: { label: string; value: string; color: string }) {
  const colors: Record<string, string> = {
    emerald: "text-emerald-400 border-emerald-500/30",
    amber: "text-amber-400 border-amber-500/30",
    cyan: "text-cyan-400 border-cyan-500/30",
    violet: "text-violet-400 border-violet-500/30",
  };
  return (
    <div className={`bg-slate-900 rounded-xl border ${colors[color]} p-4`}>
      <p className="text-sm text-slate-400">{label}</p>
      <p className={`text-2xl font-bold mt-1 ${colors[color].split(" ")[0]}`}>{value}</p>
    </div>
  );
}

function RiskTile({ name, score, level }: { name: string; score: number; level: string }) {
  const bg: Record<string, string> = {
    safe: "bg-green-500/10 border-green-500/30",
    low: "bg-emerald-500/10 border-emerald-500/30",
    medium: "bg-amber-500/10 border-amber-500/30",
    high: "bg-red-500/10 border-red-500/30",
    critical: "bg-red-700/20 border-red-500/50",
  };
  const text: Record<string, string> = { safe: "text-green-400", low: "text-emerald-400", medium: "text-amber-400", high: "text-red-400", critical: "text-red-300" };
  return (
    <div className={`rounded-lg border p-3 ${bg[level]}`}>
      <p className="text-sm font-medium text-slate-200">{name}</p>
      <p className={`text-xl font-bold ${text[level]}`}>{score}</p>
      <p className={`text-xs uppercase ${text[level]}`}>{level}</p>
    </div>
  );
}

function AlertRow({ level, protocol, title, time }: { level: string; protocol: string; title: string; time: string }) {
  const dot: Record<string, string> = { high: "bg-red-500", medium: "bg-amber-500", low: "bg-emerald-500" };
  return (
    <div className="flex items-center gap-3 p-3 rounded-lg bg-slate-800/50">
      <span className={`w-2 h-2 rounded-full ${dot[level]}`} />
      <span className="text-sm font-medium text-slate-300 w-24">{protocol}</span>
      <span className="text-sm text-slate-400 flex-1">{title}</span>
      <span className="text-xs text-slate-500">{time}</span>
    </div>
  );
}
