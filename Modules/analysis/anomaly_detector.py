import logging
import numpy as np
from sklearn.ensemble import IsolationForest


class AnomalyDetector:
    """
    Détecte et élimine les données aberrantes du dataset via Isolation Forest.
    Cache : recalcul uniquement tous les REFIT_EVERY nouveaux vols.
    Fonctionne dès 50 vols enregistrés.
    """
    MIN_ROWS    = 50
    REFIT_EVERY = 50  # Recalcule toutes les 50 nouvelles entrées

    def __init__(self):
        self._mask          = None   # Masque booléen des lignes propres
        self._anomaly_count = 0
        self._last_row_count = 0

    def _is_stale(self, n):
        return self._mask is None or (n - self._last_row_count) >= self.REFIT_EVERY

    def clean(self, df):
        """Retourne un DataFrame nettoyé des anomalies. Passe-partout si données insuffisantes."""
        n = len(df)
        if n < self.MIN_ROWS:
            return df  # Pas assez de données : on retourne le dataset brut tel quel

        if self._is_stale(n):
            values = df[['multiplier']].values
            model  = IsolationForest(contamination=0.05, random_state=42)
            labels = model.fit_predict(values)  # 1 = normal, -1 = anomalie

            self._mask          = labels == 1
            self._anomaly_count = int((labels == -1).sum())
            self._last_row_count = n

            logging.info(
                f"[AnomalyDetector] Recalcul sur {n} vols. "
                f"Anomalies détectées : {self._anomaly_count}"
            )

        return df[self._mask]

    def get_anomaly_count(self):
        """Retourne le nombre d'anomalies détectées lors du dernier calcul."""
        return self._anomaly_count
