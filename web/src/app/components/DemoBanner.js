import React from "react";
import { Sparkles } from "lucide-react";

export default function DemoBanner({ isDemoMode, setIsDemoMode, fetchData }) {
  if (!isDemoMode) return null;

  return (
    <div className="bg-gradient-to-r from-purple-900/60 via-indigo-950/70 to-purple-900/60 border-b border-purple-500/30 py-2 px-4 text-center text-xs flex items-center justify-center gap-2 text-purple-200">
      <Sparkles className="h-4 w-4 text-purple-400 animate-spin" />
      <span>
        <strong>Mode Démo Interactif Activé</strong> (L'API Python locale n'a pas été détectée sur le port 8000). Démarrez{" "}
        <code className="bg-purple-950/80 px-2 py-0.5 rounded text-purple-300 font-mono text-[11px] border border-purple-500/20">
          python api.py
        </code>{" "}
        pour synchroniser votre base réelle !
      </span>
      <button 
        onClick={() => { setIsDemoMode(false); fetchData(true); }}
        className="ml-3 bg-purple-500 hover:bg-purple-600 active:bg-purple-700 text-white font-semibold px-2 py-0.5 rounded text-[11px] transition-all"
      >
        Reconnecter l'API
      </button>
    </div>
  );
}
