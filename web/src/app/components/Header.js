import React from "react";
import { Plane, Activity, Sparkles, RefreshCw } from "lucide-react";

export default function Header({ apiOnline, isDemoMode, isRefreshing, handleSimulateFlight, handleManualRefresh }) {
  return (
    <header className="border-b border-slate-800 bg-slate-900/40 backdrop-blur-md sticky top-0 z-50 px-4 py-3 sm:px-6 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <div className="relative">
          <div className="h-9 w-9 rounded-lg bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-white shadow-lg animate-float">
            <Plane className="h-5 w-5 transform -rotate-45" />
          </div>
          <div className="absolute -bottom-1 -right-1 h-3.5 w-3.5 rounded-full bg-slate-950 flex items-center justify-center">
            <div className={`h-2.5 w-2.5 rounded-full ${apiOnline ? "bg-emerald-500 animate-pulse" : "bg-purple-500"}`} />
          </div>
        </div>
        <div>
          <h1 className="text-md sm:text-lg font-bold tracking-tight bg-gradient-to-r from-white via-slate-200 to-slate-400 bg-clip-text text-transparent flex items-center gap-1.5">
            AVIATOR FLIGHT DECK
            <span className="text-[10px] font-semibold text-purple-400 px-1.5 py-0.2 rounded border border-purple-500/20 bg-purple-500/5">V2.0</span>
          </h1>
          <p className="text-[10px] text-slate-400 flex items-center gap-1 font-mono">
            <Activity className="h-3 w-3 text-slate-500" />
            STATUS: {apiOnline ? <span className="text-emerald-400 font-bold">API CONNECTÉE</span> : <span className="text-purple-400 font-bold">MODE SIMULATEUR</span>}
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        {isDemoMode && (
          <button
            onClick={handleSimulateFlight}
            disabled={isRefreshing}
            className="bg-indigo-600 hover:bg-indigo-500 active:bg-indigo-700 disabled:opacity-50 text-white text-xs font-semibold px-3 py-2 rounded-lg border border-indigo-400/20 flex items-center gap-1.5 transition-all shadow-[0_0_15px_rgba(99,102,241,0.2)] hover:shadow-[0_0_20px_rgba(99,102,241,0.4)]"
          >
            <Sparkles className="h-3.5 w-3.5" />
            <span>Simuler un Vol</span>
          </button>
        )}

        <button
          onClick={handleManualRefresh}
          disabled={isRefreshing}
          className="bg-slate-800/80 hover:bg-slate-700 active:bg-slate-600 border border-slate-700 text-slate-300 p-2 rounded-lg transition-all flex items-center justify-center"
          title="Rafraîchir les données"
        >
          <RefreshCw className={`h-4 w-4 ${isRefreshing ? "animate-spin text-purple-400" : ""}`} />
        </button>
      </div>
    </header>
  );
}
