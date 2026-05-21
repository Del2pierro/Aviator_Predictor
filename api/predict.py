import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from Modules.dataset import Dataset
from Modules.train_predict import Predictor

router = APIRouter(tags=["Prediction"])

# Predictor est conservé en mémoire (Singleton) pour le cache intelligent
predictor = Predictor(window=50)

# Modèle de validation de données étendu pour le Dashboard Premium
class PredictionResult(BaseModel):
    last_multiplier: Optional[float]
    prediction: float
    confidence_interval: List[float]
    rolling_mean: float
    rolling_std: float
    risk_level: str
    safety_cashout: float
    
    # --- Nouvelles analyses enrichies ---
    game_phase: str
    anomalies_detected: int
    final_confidence: float
    models_metadata: Optional[Dict[str, Any]] = None


@router.get("/api/predict", response_model=PredictionResult)
def get_prediction():
    """
    Exécute l'analyse multi-modèles avec gestion de cache
    et retourne un rapport d'aide à la décision complet.
    """
    try:
        db = Dataset()
        df = db.get_data()
        
        # Gestion du cas à froid (historique trop court)
        if df.empty or len(df) < 3:
            last_val = float(df['multiplier'].iloc[-1]) if not df.empty else None
            return {
                "last_multiplier": last_val,
                "prediction": 1.0,
                "confidence_interval": [1.0, 1.0],
                "rolling_mean": 1.0,
                "rolling_std": 0.0,
                "risk_level": "DONNÉES INSUFFISANTES",
                "safety_cashout": 1.0,
                "game_phase": "INCONNUE",
                "anomalies_detected": 0,
                "final_confidence": 0.0,
                "models_metadata": {}
            }
        
        # 1. Récupération des prédictions (avec fallback intelligent : LSTM -> Ensemble -> Poly)
        pred_data = predictor.predict_next(df)
        
        # 2. Récupération des analyses complètes de l'ensemble (avec cache global intégré)
        ensemble_data = predictor.analyze_data(df)
        
        last_multiplier = float(df['multiplier'].iloc[-1])
        
        # Consolidation finale pour la réponse
        return {
            "last_multiplier":     last_multiplier,
            "prediction":          round(pred_data.get('prediction', ensemble_data['final_prediction']), 2),
            "confidence_interval": [round(c, 2) for c in pred_data.get('confidence_interval', ensemble_data['confidence_interval'])],
            "rolling_mean":        round(ensemble_data['models']['statistical'].get('rolling_mean', 1.5) if ensemble_data['models']['statistical'].get('available') else 1.5, 2),
            "rolling_std":         round(ensemble_data['models']['statistical'].get('rolling_std', 0.5) if ensemble_data['models']['statistical'].get('available') else 0.5, 2),
            "risk_level":          ensemble_data['risk_level'],
            "safety_cashout":      round(ensemble_data['safety_cashout'], 2),
            "game_phase":          ensemble_data['game_phase'],
            "anomalies_detected":  ensemble_data['anomalies_detected'],
            "final_confidence":    round(ensemble_data['final_confidence'], 2),
            "models_metadata": {
                "stat_available":  ensemble_data['models']['statistical'].get('available', False),
                "arima_available": ensemble_data['models']['arima'].get('available', False),
                "phase_available": ensemble_data['models']['phase'].get('available', False),
                "lstm_active":     predictor.lstm_model is not None and len(df) >= predictor.seq_length
            }
        }
    except Exception as e:
        logging.error(f"Erreur lors de la prédiction : {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
