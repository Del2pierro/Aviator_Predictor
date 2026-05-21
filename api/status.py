from fastapi import APIRouter, HTTPException
from Modules.dataset import Dataset

router = APIRouter(tags=["Status"])

@router.get("/api/status")
def get_status():
    """Vérifie l'état de l'API et de la base de données SQLite."""
    try:
        db = Dataset()  # Instanciation par requête pour assurer la thread-safety
        df = db.get_data()
        return {
            "status": "online",
            "total_records": len(df),
            "database_connected": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur de connexion DB : {str(e)}")
