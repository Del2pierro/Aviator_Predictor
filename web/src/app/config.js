// Centralisation de la configuration de l'application Next.js
export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

// Paramètres de télémétrie et de polling
export const POLLING_INTERVAL_MS = 2000; // Taux de rafraîchissement automatique (en ms)
export const HISTORY_LIMIT = 50;         // Nombre maximal de vols récupérés dans l'historique
