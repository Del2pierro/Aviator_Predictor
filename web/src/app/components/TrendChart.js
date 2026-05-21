import React from "react";
import { TrendingUp } from "lucide-react";
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  ReferenceLine
} from "recharts";

export default function TrendChart({ history, stats }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/20 backdrop-blur-md p-5 flex flex-col gap-4">
      <div className="flex items-center justify-between border-b border-slate-800/60 pb-3">
        <span className="text-xs font-mono font-bold tracking-wider text-slate-400 flex items-center gap-1.5">
          <TrendingUp className="h-3.5 w-3.5 text-purple-400" />
          COURBE DE TENDANCE DES CRASHS (Derniers 35 vols)
        </span>
        <div className="flex gap-4 text-[10px] font-mono text-slate-400">
          <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-purple-500" /> Multiplicateur</span>
          <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-emerald-500" /> Moyenne glissante</span>
        </div>
      </div>

      {/* Graphic element */}
      <div className="h-64 sm:h-72 w-full mt-2">
        {history && history.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart
              data={history}
              margin={{ top: 10, right: 10, left: -25, bottom: 0 }}
            >
              <defs>
                <linearGradient id="colorMultiplier" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#a855f7" stopOpacity={0.25}/>
                  <stop offset="95%" stopColor="#a855f7" stopOpacity={0.0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" opacity={0.3} />
              <XAxis 
                dataKey="index" 
                stroke="#64748b" 
                fontSize={10} 
                tickLine={false} 
                axisLine={false}
              />
              <YAxis 
                stroke="#64748b" 
                fontSize={10} 
                tickLine={false} 
                axisLine={false}
                domain={[1.0, 'auto']}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#0b0f19",
                  borderColor: "#334155",
                  borderRadius: "8px",
                  color: "#f8fafc",
                  fontSize: "11px",
                  fontFamily: "monospace"
                }}
                formatter={(value) => [`${value}x`, "Crash"]}
                labelFormatter={(label) => `Vol N°${label}`}
              />
              <ReferenceLine 
                y={stats.rolling_mean} 
                stroke="#10b981" 
                strokeDasharray="4 4"
                label={{ 
                  value: `Moy. (${stats.rolling_mean}x)`, 
                  position: "top", 
                  fill: "#10b981", 
                  fontSize: 9,
                  fontFamily: "monospace"
                }} 
              />
              <Area 
                type="monotone" 
                dataKey="multiplier" 
                stroke="#a855f7" 
                strokeWidth={2.5}
                fillOpacity={1} 
                fill="url(#colorMultiplier)" 
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-full flex items-center justify-center text-xs text-slate-500 font-mono">
            EN ATTENTE D'ENREGISTREMENTS...
          </div>
        )}
      </div>
    </div>
  );
}
