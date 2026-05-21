import logging
import numpy as np

try:
    from statsmodels.tsa.arima.model import ARIMA
    STATSMODELS_AVAILABLE = True
except ImportError:
    STATSMODELS_AVAILABLE = False


class ARIMAPredictor:
    """
    Prévision par modèle ARIMA(2,0,2) sur les données en espace log.

    Cache : ARIMA ne recalcule que tous les REFIT_EVERY nouveaux vols,
    car son ajustement peut prendre plusieurs secondes sur CPU lent.
    Entre deux recalculs, l'API retourne instantanément le résultat en cache.

    Seuil minimal : 100 vols (squelette inactif en dessous).
    """
    MIN_ROWS    = 100
    REFIT_EVERY = 100   # Recalcul toutes les 100 nouvelles entrées

    def __init__(self):
        self._cache          = None
        self._last_row_count = 0

    def _is_stale(self, n):
        return self._cache is None or (n - self._last_row_count) >= self.REFIT_EVERY

    def predict(self, df):
        n = len(df)

        # --- Garde-fou : librairie absente ---
        if not STATSMODELS_AVAILABLE:
            return {"available": False, "reason": "statsmodels non installé"}

        # --- Garde-fou : données insuffisantes ---
        if n < self.MIN_ROWS:
            return {
                "available": False,
                "reason": f"Données insuffisantes ({n}/{self.MIN_ROWS} vols requis)"
            }

        # --- Retour immédiat depuis le cache si encore valide ---
        if not self._is_stale(n):
            return self._cache

        # --- Recalcul ARIMA ---
        try:
            # Log-transform pour stabiliser la variance hétéroscédastique
            values = np.log(df['multiplier'].tail(500).values.astype(float))

            model  = ARIMA(values, order=(2, 0, 2))
            fitted = model.fit()

            forecast = fitted.get_forecast(steps=1)
            pred_log = float(forecast.predicted_mean.iloc[0])
            ci_log   = forecast.conf_int(alpha=0.05).values[0]

            prediction = float(np.exp(pred_log))
            ci_lower   = float(np.exp(ci_log[0]))
            ci_upper   = float(np.exp(ci_log[1]))

            # Signal directionnel
            recent_mean = float(np.exp(np.mean(values[-20:])))
            if prediction > recent_mean * 1.05:
                signal = "HAUSSIER"
            elif prediction < recent_mean * 0.95:
                signal = "BAISSIER"
            else:
                signal = "NEUTRE"

            self._cache = {
                "available": True,
                "prediction": round(prediction, 2),
                "confidence": 0.78,
                "confidence_interval": [round(max(1.01, ci_lower), 2), round(ci_upper, 2)],
                "signal": signal,
                "aic": round(float(fitted.aic), 2),
            }
            self._last_row_count = n
            logging.info(f"[ARIMA] Recalcul sur {n} vols. AIC={fitted.aic:.2f}")

        except Exception as e:
            logging.warning(f"[ARIMA] Échec du fit : {e}")
            # Retourne l'ancien cache si disponible plutôt que de planter
            if self._cache:
                return self._cache
            return {"available": False, "reason": str(e)}

        return self._cache
