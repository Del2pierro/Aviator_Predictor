import logging
import numpy as np

from Modules.analysis.stat_analyzer    import StatAnalyzer
from Modules.analysis.anomaly_detector import AnomalyDetector
from Modules.analysis.arima_model      import ARIMAPredictor
from Modules.analysis.phase_detector   import PhaseDetector


class EnsemblePredictor:
    """
    Chef d'orchestre du système d'analyse multi-modèles.

    Fonctionnement :
    ─────────────────────────────────────────────────────
    1. Nettoyage préalable des anomalies (Isolation Forest).
    2. Chaque expert (Stat, ARIMA, K-Means) est interrogé.
    3. Seuls les experts «disponibles» (données suffisantes) votent.
    4. La prédiction finale est une moyenne pondérée par la confiance
       déclarée de chaque expert.
    5. Le résultat global est mis en cache pendant REFIT_EVERY entrées
       pour éviter tout recalcul inutile à chaque requête API.

    Gestion des ressources (CPU 1,25 GHz) :
    ─────────────────────────────────────────────────────
    - StatAnalyzer  : < 5ms  → jamais mis en cache (toujours recalculé)
    - AnomalyDetector: cache de 50 vols
    - ARIMAPredictor : cache de 100 vols (calcul lourd)
    - PhaseDetector  : cache de 100 vols
    - EnsemblePredictor global : cache de 10 vols (réponse ultra-rapide)
    """

    REFIT_EVERY = 10  # Refresh de l'ensemble toutes les 10 nouvelles entrées

    def __init__(self):
        self.stat    = StatAnalyzer()
        self.anomaly = AnomalyDetector()
        self.arima   = ARIMAPredictor()
        self.phase   = PhaseDetector(refit_every=100)

        self._cache          = None
        self._last_row_count = 0

    def _is_stale(self, n):
        return self._cache is None or (n - self._last_row_count) >= self.REFIT_EVERY

    def predict(self, df):
        n = len(df)

        # Retour immédiat si le cache global est encore frais
        if not self._is_stale(n):
            return self._cache

        # ── 1. Nettoyage des anomalies ─────────────────────────────────────
        df_clean = self.anomaly.clean(df)

        # ── 2. Collecte des votes de chaque expert ─────────────────────────
        stat_result  = self.stat.analyze(df_clean)
        arima_result = self.arima.predict(df_clean)
        phase_result = self.phase.detect(df_clean)

        # ── 3. Agrégation pondérée (uniquement experts disponibles) ────────
        predictions = []
        weights     = []

        if stat_result.get("available"):
            predictions.append(stat_result["prediction"])
            weights.append(stat_result["confidence"])

        if arima_result.get("available"):
            predictions.append(arima_result["prediction"])
            weights.append(arima_result["confidence"])

        if predictions:
            total_weight      = sum(weights)
            final_prediction  = sum(p * w for p, w in zip(predictions, weights)) / total_weight
            final_confidence  = sum(weights) / len(weights)
        else:
            # Repli de dernier recours : médiane brute
            final_prediction = float(np.median(df['multiplier'].values)) if n > 0 else 1.5
            final_confidence = 0.30

        # ── 4. Intervalle de confiance global (moyenne des CI disponibles) ─
        available_results = [r for r in [stat_result, arima_result] if r.get("available") and "confidence_interval" in r]
        if available_results:
            ci_lower = float(np.mean([r["confidence_interval"][0] for r in available_results]))
            ci_upper = float(np.mean([r["confidence_interval"][1] for r in available_results]))
        else:
            ci_lower = max(1.01, final_prediction * 0.70)
            ci_upper = final_prediction * 1.50

        # ── 5. Niveau de risque et Safety Cashout ─────────────────────────
        rolling_std = float(df['multiplier'].std()) if n >= 10 else 0.0

        if rolling_std > 2.0:
            risk_level    = "ÉLEVÉ"
            safety_cashout = min(1.30, max(1.10, final_prediction - 0.5))
        elif rolling_std > 1.0:
            risk_level    = "MODÉRÉ"
            safety_cashout = max(1.20, final_prediction - 0.3)
        else:
            risk_level    = "FAIBLE"
            safety_cashout = max(1.30, final_prediction - 0.1)

        final_prediction = max(1.01, final_prediction)
        safety_cashout   = max(1.01, min(safety_cashout, final_prediction))

        # ── 6. Construction et mise en cache du résultat enrichi ───────────
        self._cache = {
            "final_prediction":   round(final_prediction, 2),
            "safety_cashout":     round(safety_cashout, 2),
            "risk_level":         risk_level,
            "confidence_interval":[round(max(1.01, ci_lower), 2), round(ci_upper, 2)],
            "final_confidence":   round(final_confidence, 2),
            "game_phase":         phase_result.get("phase", "INCONNUE"),
            "anomalies_detected": self.anomaly.get_anomaly_count(),
            "models": {
                "statistical": stat_result,
                "arima":       arima_result,
                "phase":       phase_result,
            }
        }
        self._last_row_count = n

        logging.info(
            f"[Ensemble] Cache rafraîchi sur {n} vols. "
            f"Prédiction={final_prediction:.2f} | Phase={phase_result.get('phase','?')}"
        )

        return self._cache
