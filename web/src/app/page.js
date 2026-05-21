"use client";

import React, { useState, useEffect, useRef } from "react";
import { Plane } from "lucide-react";

// Importation des nouveaux composants modulaires
import DemoBanner from "./components/DemoBanner";
import Header from "./components/Header";
import PredictionRadar from "./components/PredictionRadar";
import TelemetryStats from "./components/TelemetryStats";
import TrendChart from "./components/TrendChart";
import FlightLogTable from "./components/FlightLogTable";
import Footer from "./components/Footer";

// Configuration centralisée
import { API_URL, POLLING_INTERVAL_MS, HISTORY_LIMIT } from "./config";

export default function Dashboard() {
  const [mounted, setMounted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [apiOnline, setApiOnline] = useState(false);
  
  // Données de l'API ou Démo
  const [history, setHistory] = useState([]);
  const [stats, setStats] = useState({
    last_multiplier: 1.0,
    prediction: 1.0,
    confidence_interval: [1.0, 1.0],
    rolling_mean: 1.0,
    rolling_std: 0.0,
    risk_level: "CHARGEMENT...",
    safety_cashout: 1.0
  });
  const [totalRecords, setTotalRecords] = useState(0);

  // Intervalle de polling
  const pollingInterval = useRef(null);

  // Éviter l'erreur d'hydratation Next.js/Recharts
  useEffect(() => {
    setMounted(true);
  }, []);

  // Charger les données initiales et démarrer le polling
  useEffect(() => {
    if (!mounted) return;
    
    fetchData(true);
    
    // Polling automatique dynamique (défini dans config)
    pollingInterval.current = setInterval(() => {
      fetchData(false);
    }, POLLING_INTERVAL_MS);

    return () => {
      if (pollingInterval.current) clearInterval(pollingInterval.current);
    };
  }, [mounted, isDemoMode]);

  // Fonction centrale de récupération des données
  const fetchData = async (showLoader = false) => {
    if (showLoader) setLoading(true);
    
    if (isDemoMode) {
      // MODE DÉMO INTERACTIF
      simulateDemoData();
      setLoading(false);
      setApiOnline(false);
      return;
    }

    try {
      // Tentative de connexion à l'API locale FastAPI
      const statusRes = await fetch(`${API_URL}/api/status`);
      if (!statusRes.ok) throw new Error("API Offline");
      
      const statusData = await statusRes.json();
      setTotalRecords(statusData.total_records);
      setApiOnline(true);

      // Historique
      const historyRes = await fetch(`${API_URL}/api/history?limit=${HISTORY_LIMIT}`);
      const historyData = await historyRes.json();
      
      // Formater pour le graphique (besoin d'ordre chronologique)
      const formattedHistory = historyData.map((item, index) => ({
        index: index + 1,
        multiplier: item.multiplier,
        time: new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
      }));
      setHistory(formattedHistory);

      // Prédictions
      const predictRes = await fetch(`${API_URL}/api/predict`);
      const predictData = await predictRes.json();
      setStats(predictData);
      
      setIsDemoMode(false);
    } catch (err) {
      console.warn("FastAPI indisponible, basculement en Mode Démo interactif:", err.message);
      setApiOnline(false);
      setIsDemoMode(true); // Basculement auto vers le mode démo si hors-ligne
    } finally {
      setLoading(false);
    }
  };

  // Simuler des données cohérentes en mode démo
  const simulateDemoData = () => {
    // Si l'historique est vide, on l'initialise avec 35 valeurs réalistes
    setHistory(prev => {
      if (prev.length > 0) return prev;
      
      const initialHistory = [];
      let baseTime = Date.now() - 30 * 60000;
      for (let i = 0; i < 35; i++) {
        // Distribution réaliste pour Aviator (beaucoup de petits multiplicateurs, quelques gros)
        const rand = Math.random();
        let mult = 1.0;
        if (rand < 0.1) mult = 1.0 + Math.random() * 0.2; // 1.0 - 1.2
        else if (rand < 0.6) mult = 1.2 + Math.random() * 1.5; // 1.2 - 2.7
        else if (rand < 0.85) mult = 2.7 + Math.random() * 4.0; // 2.7 - 6.7
        else if (rand < 0.97) mult = 6.7 + Math.random() * 15.0; // 6.7 - 21.7
        else mult = 20.0 + Math.random() * 80.0; // Jackpots!

        initialHistory.push({
          index: i + 1,
          multiplier: parseFloat(mult.toFixed(2)),
          time: new Date(baseTime + i * 60000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
        });
      }
      return initialHistory;
    });

    setHistory(currentHistory => {
      if (currentHistory.length === 0) return currentHistory;
      
      const values = currentHistory.map(h => h.multiplier);
      const last_multiplier = values[values.length - 1];
      
      // Calcul des statistiques
      const mean = values.reduce((a, b) => a + b, 0) / values.length;
      const variance = values.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / values.length;
      const std = Math.sqrt(variance);
      
      // Simuler une prédiction
      const prediction = mean + (Math.random() - 0.5) * std * 0.4;
      const ci_lower = Math.max(1.0, prediction - 1.96 * (std * 0.3));
      const ci_upper = prediction + 1.96 * (std * 0.3);
      
      let risk_level = "MODÉRÉ";
      let safety_cashout = 1.50;
      if (std > 4) {
        risk_level = "ÉLEVÉ (Haute volatilité)";
        safety_cashout = 1.25;
      } else if (std < 1.5) {
        risk_level = "FAIBLE";
        safety_cashout = 1.80;
      }

      setStats({
        last_multiplier,
        prediction: parseFloat(Math.max(1.05, prediction).toFixed(2)),
        confidence_interval: [parseFloat(ci_lower.toFixed(2)), parseFloat(ci_upper.toFixed(2))],
        rolling_mean: parseFloat(mean.toFixed(2)),
        rolling_std: parseFloat(std.toFixed(2)),
        risk_level,
        safety_cashout: parseFloat(Math.min(safety_cashout, prediction * 0.9).toFixed(2))
      });
      setTotalRecords(currentHistory.length + 540); // Ajoute un faux historique global
      
      return currentHistory;
    });
  };

  // Simuler l'ajout d'une nouvelle valeur en mode Démo
  const handleSimulateFlight = () => {
    setIsRefreshing(true);
    
    // Distribution réaliste d'un vol Aviator
    const rand = Math.random();
    let newMult = 1.0;
    if (rand < 0.12) newMult = 1.0 + Math.random() * 0.15; // Crash instantané
    else if (rand < 0.65) newMult = 1.15 + Math.random() * 1.35; // Petit multiplicateur
    else if (rand < 0.88) newMult = 2.5 + Math.random() * 5.0; // Moyen
    else if (rand < 0.98) newMult = 7.5 + Math.random() * 18.0; // Gros vol
    else newMult = 25.0 + Math.random() * 120.0; // Envolée sauvage!

    newMult = parseFloat(newMult.toFixed(2));

    setTimeout(() => {
      setHistory(prev => {
        const updated = [...prev];
        updated.shift(); // Enlever le plus vieux
        // Re-indexer
        const reIndexed = updated.map((item, idx) => ({
          ...item,
          index: idx + 1
        }));
        
        // Ajouter le nouveau
        reIndexed.push({
          index: reIndexed.length + 1,
          multiplier: newMult,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
        });
        return reIndexed;
      });
      setIsRefreshing(false);
    }, 600);
  };

  const handleManualRefresh = () => {
    setIsRefreshing(true);
    fetchData(false).then(() => {
      setTimeout(() => setIsRefreshing(false), 500);
    });
  };

  if (!mounted) return null;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans scanline-effect">
      
      {/* 🚀 BANDEAU DÉMO OU LIVE */}
      <DemoBanner 
        isDemoMode={isDemoMode} 
        setIsDemoMode={setIsDemoMode} 
        fetchData={fetchData} 
      />

      {/* 💻 HEADER cockpit */}
      <Header 
        apiOnline={apiOnline}
        isDemoMode={isDemoMode}
        isRefreshing={isRefreshing}
        handleSimulateFlight={handleSimulateFlight}
        handleManualRefresh={handleManualRefresh}
      />

      {/* 📊 MAIN CONTENT */}
      {loading ? (
        <div className="flex-1 flex flex-col items-center justify-center gap-4 py-20">
          <div className="relative flex items-center justify-center">
            <div className="h-16 w-16 rounded-full border-t-2 border-r-2 border-purple-500 animate-spin"></div>
            <Plane className="h-6 w-6 text-purple-400 absolute animate-pulse transform -rotate-45" />
          </div>
          <p className="text-slate-400 text-xs font-mono tracking-wider animate-pulse">SYNCHRONISATION DES INSTRUMENTS...</p>
        </div>
      ) : (
        <main className="flex-1 p-4 sm:p-6 max-w-7xl mx-auto w-full grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* ================= LEFT / COLUMN 1: METRICS & PREDICTOR ================= */}
          <div className="lg:col-span-1 flex flex-col gap-6">
            <PredictionRadar stats={stats} />
            <TelemetryStats stats={stats} totalRecords={totalRecords} />
          </div>

          {/* ================= RIGHT / COLUMN 2 & 3: GRAPHICS & VOL HISTORY ================= */}
          <div className="lg:col-span-2 flex flex-col gap-6 min-w-0">
            <TrendChart history={history} stats={stats} />
            <FlightLogTable history={history} />
          </div>

        </main>
      )}

      {/* 💻 FOOTER dashboard */}
      <Footer />

    </div>
  );
}
