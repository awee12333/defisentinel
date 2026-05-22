export default function ProtocolsPage() {
  const protocols = [
    { name: "Aave", chain: "Ethereum", tvl: "$12.5B", category: "Lending", score: 22, level: "low" },
    { name: "Uniswap", chain: "Ethereum", tvl: "$5.8B", category: "DEX", score: 18, level: "low" },
    { name: "Lido", chain: "Ethereum", tvl: "$15.2B", category: "Staking", score: 35, level: "medium" },
    { name: "MakerDAO", chain: "Ethereum", tvl: "$8.1B", category: "Lending", score: 28, level: "low" },
    { name: "Curve", chain: "Ethereum", tvl: "$2.4B", category: "DEX", score: 45, level: "medium" },
    { name: "Compound", chain: "Ethereum", tvl: "$2.1B", category: "Lending", score: 20, level: "low" },
    { name: "Stargate", chain: "Multichain", tvl: "$450M", category: "Bridge", score: 62, level: "high" },
    { name: "GMX", chain: "Arbitrum", tvl: "$520M", category: "Perps", score: 38, level: "medium" },
  ];

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Monitored Protocols</h1>
      <div className="bg-slate-900 rounded-xl border border-slate-700 overflow-hidden">
        <table className="w-full">
          <thead className="bg-slate-800">
            <tr>
              <th className="text-left p-4 text-sm text-slate-400">Protocol</th>
              <th className="text-left p-4 text-sm text-slate-400">Chain</th>
              <th className="text-right p-4 text-sm text-slate-400">TVL</th>
              <th className="text-left p-4 text-sm text-slate-400">Category</th>
              <th className="text-right p-4 text-sm text-slate-400">Risk Score</th>
              <th className="text-left p-4 text-sm text-slate-400">Level</th>
            </tr>
          </thead>
          <tbody>
            {protocols.map((p) => (
              <tr key={p.name} className="border-t border-slate-700 hover:bg-slate-800/50">
                <td className="p-4 font-medium">{p.name}</td>
                <td className="p-4 text-slate-400">{p.chain}</td>
                <td className="p-4 text-right text-slate-300">{p.tvl}</td>
                <td className="p-4 text-slate-400">{p.category}</td>
                <td className="p-4 text-right font-mono">{p.score}</td>
                <td className="p-4">
                  <span className={`px-2 py-1 rounded text-xs font-medium ${
                    p.level === "high" ? "bg-red-500/20 text-red-400" :
                    p.level === "medium" ? "bg-amber-500/20 text-amber-400" :
                    "bg-emerald-500/20 text-emerald-400"
                  }`}>{p.level.toUpperCase()}</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
