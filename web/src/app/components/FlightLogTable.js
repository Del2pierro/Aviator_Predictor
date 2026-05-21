import React from "react";
import { History } from "lucide-react";

// Obtenir la couleur en fonction du multiplicateur
const getMultiplierColor = (val) => {
  if (val < 1.20) return "text-red-500 bg-red-500/10 border-red-500/20";
  if (val < 2.00) return "text-slate-400 bg-slate-500/10 border-slate-500/20";
  if (val < 5.00) return "text-purple-400 bg-purple-500/10 border-purple-500/20";
  if (val < 10.00) return "text-orange-400 bg-orange-500/10 border-orange-500/20";
  return "text-amber-400 bg-amber-500/15 border-amber-500/30 animate-pulse font-bold";
};

export default function FlightLogTable({ history }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/20 backdrop-blur-md p-5 flex flex-col gap-4">
      <span className="text-xs font-mono font-bold tracking-wider text-slate-400 flex items-center gap-1.5 border-b border-slate-800/60 pb-3">
        <History className="h-3.5 w-3.5 text-purple-400" />
        HISTORIQUE DÉTAILLÉ DE LA FLOTTE (Ordre Chronologique Inverse)
      </span>

      <div className="overflow-x-auto max-h-[280px]">
        <table className="w-full text-left text-xs text-slate-300 font-mono">
          <thead className="sticky top-0 bg-slate-900 text-slate-400 border-b border-slate-800 text-[10px] tracking-wider uppercase">
            <tr>
              <th className="py-2.5 px-3">Numéro Vol</th>
              <th className="py-2.5 px-3">Heure Capture</th>
              <th className="py-2.5 px-3 text-right">Coefficient de Crash</th>
              <th className="py-2.5 px-3 text-center">Niveau d'Explosion</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/50">
            {history && history.length > 0 ? (
              [...history].reverse().map((item, idx) => {
                let levelText = "Moyen";
                if (item.multiplier < 1.20) levelText = "Crash Instantané";
                else if (item.multiplier < 2.00) levelText = "Faible Vol";
                else if (item.multiplier < 5.00) levelText = "Vitesse Croisière";
                else if (item.multiplier < 10.00) levelText = "Haute Altitude";
                else levelText = "HORS D'ATMOSPHÈRE 🚀";

                return (
                  <tr key={idx} className="hover:bg-slate-900/40 transition-colors">
                    <td className="py-2.5 px-3 text-slate-500">Vol #{item.index}</td>
                    <td className="py-2.5 px-3 text-slate-400">{item.time || "En direct"}</td>
                    <td className="py-2.5 px-3 text-right font-black text-slate-100">{item.multiplier.toFixed(2)}x</td>
                    <td className="py-2.5 px-3 text-center">
                      <span className={`inline-block px-2 py-0.5 rounded text-[9px] border font-bold ${getMultiplierColor(item.multiplier)}`}>
                        {levelText}
                      </span>
                    </td>
                  </tr>
                );
              })
            ) : (
              <tr>
                <td colSpan="4" className="py-8 text-center text-slate-500">
                  Aucun vol détecté en base pour le moment. Lisez vos écrans de jeu !
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
