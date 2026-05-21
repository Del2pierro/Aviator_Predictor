import React from "react";
import { Database } from "lucide-react";

export default function TelemetryStats({ stats, totalRecords }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/20 backdrop-blur-md p-5 flex flex-col gap-4">
      <span className="text-xs font-mono font-bold tracking-wider text-slate-400 flex items-center gap-1.5 border-b border-slate-800/60 pb-3">
        <Database className="h-3.5 w-3.5 text-purple-400" />
        SYSTÈME DE TÉLÉMÉTRIE
      </span>

      <div className="grid grid-cols-2 gap-4">
        {/* STAT CARD 1 */}
        <div className="rounded-xl bg-slate-950/40 border border-slate-900 p-3">
          <p className="text-[10px] font-mono text-slate-500 uppercase">Moyenne Mobile (50)</p>
          <p className="text-lg font-extrabold text-slate-200 mt-0.5">{stats.rolling_mean}x</p>
          <p className="text-[9px] text-slate-500 leading-none mt-1">Multiplicateur médian de tendance</p>
        </div>

        {/* STAT CARD 2 */}
        <div className="rounded-xl bg-slate-950/40 border border-slate-900 p-3">
          <p className="text-[10px] font-mono text-slate-500 uppercase">Écart-Type (StDev)</p>
          <p className="text-lg font-extrabold text-slate-200 mt-0.5">{stats.rolling_std}</p>
          <p className="text-[9px] text-slate-500 leading-none mt-1">Dispersion (Instabilité globale)</p>
        </div>

        {/* STAT CARD 3 */}
        <div className="rounded-xl bg-slate-950/40 border border-slate-900 p-3">
          <p className="text-[10px] font-mono text-slate-500 uppercase">Dernier Décollage</p>
          <p className="text-lg font-extrabold text-slate-200 mt-0.5">{stats.last_multiplier}x</p>
          <p className="text-[9px] text-slate-500 leading-none mt-1">Point de crash du dernier vol</p>
        </div>

        {/* STAT CARD 4 */}
        <div className="rounded-xl bg-slate-950/40 border border-slate-900 p-3">
          <p className="text-[10px] font-mono text-slate-500 uppercase">Vols Enregistrés</p>
          <p className="text-lg font-extrabold text-slate-200 mt-0.5">{totalRecords}</p>
          <p className="text-[9px] text-slate-500 leading-none mt-1">Total de la base SQLite</p>
        </div>
      </div>
    </div>
  );
}
