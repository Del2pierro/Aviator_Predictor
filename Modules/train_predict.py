import os
import json
import logging
import numpy as np
import pandas as pd

from Modules.analysis.ensemble import EnsemblePredictor

# Import conditionnel PyTorch (LSTM)
try:
    import torch
    from Modules.lstm_model import AviatorLSTM
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class Predictor:
    """
    Moteur de prédiction principal.

    Hiérarchie d'activation (la plus riche disponible l'emporte) :
    ──────────────────────────────────────────────────────────────
    1. LSTM  (si PyTorch installé + aviator_lstm.pth présent)
    2. Ensemble multi-modèles (Stat + ARIMA + K-Means)
    3. Régression polynomiale de degré 2 (toujours disponible)
    """

    def __init__(self, window=50):
        self.window    = window
        self.lstm_model = None
        self.seq_length = 10
        self.ensemble   = EnsemblePredictor()  # Singleton en mémoire

        self._load_lstm()

    # ── Chargement du modèle LSTM ──────────────────────────────────────────
    def _load_lstm(self):
        if not TORCH_AVAILABLE:
            return

        model_path = "Modules/aviator_lstm.pth"
        meta_path  = "Modules/lstm_metadata.json"

        if os.path.exists(model_path) and os.path.exists(meta_path):
            try:
                with open(meta_path, "r") as f:
                    meta = json.load(f)

                self.seq_length = meta.get("sequence_length", 10)
                self.lstm_model = AviatorLSTM(
                    input_size=meta.get("input_size", 1),
                    hidden_size=meta.get("hidden_size", 64),
                    num_layers=meta.get("num_layers", 2),
                    output_size=meta.get("output_size", 1)
                )
                self.lstm_model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
                self.lstm_model.eval()
                logging.info("🧠 [SYSTEM] Modèle LSTM chargé avec succès.")
            except Exception as e:
                logging.warning(f"⚠️ [SYSTEM] Impossible de charger le LSTM : {e}. Repli Ensemble.")
                self.lstm_model = None

    # ── Interface publique ─────────────────────────────────────────────────
    def analyze_data(self, df):
        """
        Retourne l'analyse complète de l'ensemble multi-modèles.
        Utilisé par l'API pour la réponse enrichie.
        """
        return self.ensemble.predict(df)

    def predict_next(self, df):
        """
        Retourne uniquement la prédiction et l'intervalle de confiance.
        Priorité : LSTM → Ensemble → Polynomial.
        """
        # ── Niveau 1 : LSTM ────────────────────────────────────────────────
        if self.lstm_model is not None and len(df) >= self.seq_length:
            try:
                recent     = df['multiplier'].tail(self.seq_length).values.astype(np.float32)
                log_recent = np.log(recent)
                tensor     = torch.tensor(log_recent, dtype=torch.float32).unsqueeze(0).unsqueeze(-1)

                with torch.no_grad():
                    pred_log = self.lstm_model(tensor).item()

                prediction  = float(np.exp(pred_log))
                
                # Calcul de l'ecart-type dans l'espace Log pour contrer la dissymetrie des multiplicateurs
                log_multipliers = np.log(df['multiplier'].values.astype(np.float32))
                rolling_std_log = float(log_multipliers[-self.window:].std()) if len(df) >= self.window else float(log_multipliers.std())
                
                # Intervalle de confiance calcule dans l'espace Log (normalise)
                ci_lower_log    = pred_log - 1.96 * (rolling_std_log * 0.5)
                ci_upper_log    = pred_log + 1.96 * (rolling_std_log * 0.5)
                
                # Retour a l'espace reel par exponentiation
                ci_lower        = float(np.exp(ci_lower_log))
                ci_upper        = float(np.exp(ci_upper_log))

                return {
                    'prediction':          prediction,
                    'confidence_interval': (max(1.01, ci_lower), ci_upper)
                }
            except Exception as e:
                logging.warning(f"⚠️ Erreur LSTM : {e}. Repli Ensemble.")

        # ── Niveau 2 : Ensemble multi-modèles ─────────────────────────────
        ensemble_result = self.ensemble.predict(df)
        return {
            'prediction':          ensemble_result['final_prediction'],
            'confidence_interval': ensemble_result['confidence_interval']
        }

    def _polynomial_fallback(self, df):
        """Régression polynomiale de degré 2 — toujours disponible."""
        from sklearn.linear_model import LinearRegression
        from sklearn.preprocessing import PolynomialFeatures

        recent  = df.tail(100)
        X       = np.arange(len(recent)).reshape(-1, 1)
        y       = recent['multiplier'].values
        poly    = PolynomialFeatures(degree=2)
        X_poly  = poly.fit_transform(X)
        model   = LinearRegression().fit(X_poly, y)
        next_X  = poly.transform(np.array([[len(recent)]]))
        pred    = model.predict(next_X)[0]
        resid   = y - model.predict(X_poly)
        std_r   = np.std(resid)

        return {
            'prediction':          float(max(1.01, pred)),
            'confidence_interval': (float(pred - 1.96 * std_r), float(pred + 1.96 * std_r))
        }