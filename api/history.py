import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from Modules.dataset import Dataset

router = APIRouter(tags=["History"])

# Modèle de validation de données (Pydantic)
class MultiplierEntry(BaseModel):
    multiplier: float

@router.get("/api/history")
def get_history(limit: int = 100):
    """Retourne l'historique récent des multiplicateurs triés par ordre chronologique."""
    try:
        db = Dataset()  # Instanciation par requête pour assurer la thread-safety
        df = db.get_data()
        if df.empty:
            return []
        df_recent = df.tail(limit)
        return df_recent.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/add")
def add_multiplier(entry: MultiplierEntry):
    """Permet à un capteur externe d'insérer un nouveau multiplicateur en base."""
    try:
        if entry.multiplier <= 0:
            raise HTTPException(status_code=400, detail="Le multiplicateur doit être supérieur à 0.")
        db = Dataset()  # Instanciation par requête
        db.add_entry(entry.multiplier)
        logging.info(f"Nouveau multiplicateur inséré via API : {entry.multiplier}")
        return {"status": "success", "added": entry.multiplier}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
