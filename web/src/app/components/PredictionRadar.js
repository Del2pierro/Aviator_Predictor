import React from "react";
import { Sliders, TrendingUp, ShieldAlert } from "lucide-react";

// Couleur du badge de risque calculée localement pour l'isolation
const getRiskColor = (level) => {
  if (level.includes("ÉLEVÉ")) return "from-red-500/20 to-red-600/10 text-red-400 border-red-500/30 shadow-[0_0_15px_rgba(239,68,68,0.15)]";
  if (level.includes("MODÉRÉ")) return "from-amber-500/20 to-amber-600/10 text-amber-400 border-amber-500/30 shadow-[0_0_15px_rgba(245,158,11,0.1)]";
  if (level.includes("FAIBLE")) return "from-emerald-500/20 to-emerald-600/10 text-emerald-400 border-emerald-500/30";
  return "from-slate-500/20 to-slate-600/10 text-slate-400 border-slate-500/30";
};

export default function PredictionRadar({ stats }) {
  return (
    <div className="rounded-2xl border border-purple-500/20 bg-slate-900/50 backdrop-blur-md p-5 relative overflow-hidden shadow-[0_0_30px_rgba(139,92,246,0.05)]">
      {/* Subtle neon glowing background */}
      <div className="absolute -right-10 -top-10 h-32 w-32 rounded-full bg-purple-500/10 blur-3xl pointer-events-none" />
      <div className="absolute -left-10 -bottom-10 h-32 w-32 rounded-full bg-indigo-500/10 blur-3xl pointer-events-none" />
      
      <div className="flex items-center justify-between border-b border-slate-800/60 pb-3 mb-4">
        <span className="text-xs font-mono font-bold tracking-wider text-slate-400 flex items-center gap-1.5">
          <Sliders className="h-3.5 w-3.5 text-purple-400" />
          PREDICTION RADAR
        </span>
        <div className="flex items-center gap-2">
          {stats.models_metadata?.lstm_active && (
            <span className="text-[9px] font-extrabold px-2 py-0.5 rounded-full border border-purple-500/30 bg-purple-950/40 text-purple-300 shadow-[0_0_10px_rgba(168,85,247,0.15)] flex items-center gap-1">
              <span className="h-1.5 w-1.5 rounded-full bg-purple-400 animate-pulse" />
              🧠 LSTM ACTIVE
            </span>
          )}
          <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border bg-gradient-to-r ${getRiskColor(stats.risk_level || "CHARGEMENT...")}`}>
            {stats.risk_level}
          </span>
        </div>
      </div>

      {/* ESTIMATED NEXT MULTIPLIER */}
      <div className="text-center py-6 relative">
        <p className="text-slate-400 text-[10px] font-mono tracking-widest uppercase mb-1">PROCHAIN CRASH ESTIMÉ</p>
        <div className="text-5xl font-black text-transparent bg-gradient-to-r from-white via-purple-100 to-purple-400 bg-clip-text tracking-tighter drop-shadow-md select-none animate-neon-pulse">
          {stats.prediction}x
        </div>
        <div className="mt-2 text-[11px] text-slate-500 font-mono">
          Confiance : {stats.confidence_interval ? `[${stats.confidence_interval[0]}x - ${stats.confidence_interval[1]}x]` : "calcul..."}
        </div>
      </div>

      {/* RECOMMENDED CASHOUT (MASTER METRIC) */}
      <div className="rounded-xl border border-emerald-500/20 bg-emerald-950/20 p-4 mt-1 flex items-center justify-between relative overflow-hidden">
        <div className="absolute right-3 top-3 bg-emerald-500/10 p-1 rounded-md">
          <TrendingUp className="h-4 w-4 text-emerald-400" />
        </div>
        <div>
          <p className="text-emerald-400 text-[10px] font-mono font-bold tracking-wider mb-0.5 uppercase flex items-center gap-1">
            CASHOUT DE SÉCURITÉ
          </p>
          <p className="text-slate-400 text-[10px] leading-tight max-w-[200px]">
            Sécurisez vos gains à ce seuil calculé d'après volatilité.
          </p>
        </div>
        <div className="text-right">
          <span className="text-2xl font-black text-emerald-400 tracking-tight">{stats.safety_cashout}x</span>
        </div>
      </div>

      {/* IMPORTANT SYSTEM WARNING */}
      <div className="mt-4 rounded-xl bg-slate-950/60 border border-slate-800/80 p-3 flex gap-2.5 items-start">
        <ShieldAlert className="h-4 w-4 text-amber-500 shrink-0 mt-0.5" />
        <div>
          <p className="text-[10px] font-bold text-slate-300 uppercase font-mono">Guide de Vol Tactique</p>
          <p className="text-[10px] text-slate-400 leading-normal mt-0.5">
            La régression polynomiale de degré 2 anticipe la courbure de tendance sur les 100 derniers points. Encaissez toujours avant la prédiction haute pour contrer la dispersion.
          </p>
        </div>
      </div>
    </div>
  );
}
