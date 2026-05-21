import logging
from collections import Counter
import numpy as np
from sklearn.cluster import KMeans


class PhaseDetector:
    """
    Détecte la phase de jeu courante (ASPIRATION / NEUTRE / REDISTRIBUTION)
    par clustering K-Means sur l'historique des multiplicateurs.

    Cache : recalcule le modèle K-Means tous les REFIT_EVERY nouveaux vols.
    La détection de phase courante utilise les 10 derniers vols.

    Seuil minimal : 300 vols (squelette inactif en dessous).
    """
    MIN_ROWS    = 300
    N_CLUSTERS  = 3
    REFIT_EVERY = 100

    def __init__(self, refit_every=100):
        self.REFIT_EVERY = refit_every
        self._model          = None
        self._cluster_labels = {}
        self._cache          = None
        self._last_row_count = 0

    def _is_stale(self, n):
        return self._cache is None or (n - self._last_row_count) >= self.REFIT_EVERY

    def _label_clusters(self, centers):
        """
        Associe automatiquement un label lisible à chaque cluster
        en triant les centres par valeur croissante.
        """
        sorted_by_value = sorted(enumerate(centers), key=lambda x: x[1])
        label_names = ["ASPIRATION", "NEUTRE", "REDISTRIBUTION"]
        return {idx: label_names[rank] for rank, (idx, _) in enumerate(sorted_by_value)}

    def detect(self, df):
        n = len(df)

        if n < self.MIN_ROWS:
            return {
                "available": False,
                "reason": f"Données insuffisantes ({n}/{self.MIN_ROWS} vols requis)",
                "phase": "INCONNUE"
            }

        if not self._is_stale(n):
            return self._cache

        try:
            values = df['multiplier'].values.reshape(-1, 1)

            self._model = KMeans(n_clusters=self.N_CLUSTERS, random_state=42, n_init=10)
            self._model.fit(values)

            centers = self._model.cluster_centers_.flatten()
            self._cluster_labels = self._label_clusters(centers)

            # Phase courante = cluster majoritaire sur les 10 derniers vols
            recent        = df['multiplier'].tail(10).values.reshape(-1, 1)
            recent_labels = self._model.predict(recent)
            dominant_idx  = Counter(recent_labels).most_common(1)[0][0]
            current_phase = self._cluster_labels[dominant_idx]

            self._cache = {
                "available": True,
                "phase": current_phase,
                "confidence": 0.70,
                "cluster_centers": {
                    self._cluster_labels[i]: round(float(c), 2)
                    for i, c in enumerate(centers)
                },
            }
            self._last_row_count = n
            logging.info(f"[PhaseDetector] Recalcul sur {n} vols. Phase : {current_phase}")

        except Exception as e:
            logging.warning(f"[PhaseDetector] Erreur : {e}")
            if self._cache:
                return self._cache
            return {"available": False, "reason": str(e), "phase": "INCONNUE"}

        return self._cache
