import React from "react";
import { Database } from "lucide-react";

export default function Footer() {
  return (
    <footer className="border-t border-slate-900 bg-slate-950/60 py-4 px-6 text-center text-[10px] text-slate-500 font-mono mt-auto flex flex-col sm:flex-row items-center justify-between gap-2">
      <p className="flex items-center gap-1 justify-center">
        <Database className="h-3 w-3 text-slate-600" />
        Base SQLite : <span className="text-slate-400">aviator_data.db</span> | Mode de Calcul : Régression polynomiale par Moindres Carrés Ordinaires (OLS)
      </p>
      <p>© 2026 Aviator Prediction System. Conçu pour le pair-programming de haut niveau.</p>
    </footer>
  );
}
