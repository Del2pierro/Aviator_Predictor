import os
import uvicorn
from dotenv import load_dotenv

# Charger les variables du fichier .env
load_dotenv()

if __name__ == "__main__":
    # Récupération dynamique depuis l'environnement avec valeurs par défaut de secours
    host = os.environ.get("API_HOST", "127.0.0.1")
    port = int(os.environ.get("API_PORT", "8000"))
    
    print(f"🚀 [SYSTEM] Démarrage du serveur sur http://{host}:{port}")
    uvicorn.run("api.main:app", host=host, port=port, reload=True)
