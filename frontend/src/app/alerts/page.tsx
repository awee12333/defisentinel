export default function AlertsPage() {
  const alerts = [
    { id: 1, level: "high", protocol: "Stargate", title: "TVL drop >15% in 24h", desc: "Potential bridge exploit or mass withdrawal event detected", time: "2 min ago" },
    { id: 2, level: "medium", protocol: "Curve", title: "Oracle deviation exceeds threshold", desc: "CRV/USD oracle showing 0.5% deviation from TWAP", time: "18 min ago" },
    { id: 3, level: "medium", protocol: "Lido", title: "Governance proposal risk", desc: "Proposal #142 may affect stETH withdrawal mechanics", time: "1 hour ago" },
    { id: 4, level: "low", protocol: "Aave", title: "Utilization rate spike", desc: "USDC market utilization reached 92%", time: "3 hours ago" },
    { id: 5, level: "high", protocol: "GMX", title: "Large position liquidation", desc: "$4.2M long position approaching liquidation threshold", time: "5 hours ago" },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Alerts</h1>
        <div className="flex gap-2">
          <button className="px-3 py-1.5 rounded-lg bg-red-500/20 text-red-400 text-sm">High (2)</button>
          <button className="px-3 py-1.5 rounded-lg bg-amber-500/20 text-amber-400 text-sm">Medium (2)</button>
          <button className="px-3 py-1.5 rounded-lg bg-emerald-500/20 text-emerald-400 text-sm">Low (1)</button>
        </div>
      </div>
      <div className="space-y-3">
        {alerts.map((a) => (
          <div key={a.id} className="bg-slate-900 rounded-xl border border-slate-700 p-4">
            <div className="flex items-start gap-3">
              <span className={`mt-1 w-3 h-3 rounded-full ${
                a.level === "high" ? "bg-red-500" : a.level === "medium" ? "bg-amber-500" : "bg-emerald-500"
              }`} />
              <div className="flex-1">
                <div className="flex items-center justify-between">
                  <h3 className="font-medium">{a.title}</h3>
                  <span className="text-xs text-slate-500">{a.time}</span>
                </div>
                <p className="text-sm text-slate-400 mt-1">{a.desc}</p>
                <span className="inline-block mt-2 px-2 py-0.5 rounded bg-slate-800 text-xs text-slate-300">{a.protocol}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
