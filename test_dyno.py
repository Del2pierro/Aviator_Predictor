import sys
import os
import io

# Force UTF-8 output pour eviter les erreurs d'encodage cp1252 sur Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Ajout du chemin du projet pour s'assurer que les imports fonctionnent
sys.path.append(os.path.abspath("."))

import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

from api.predict import get_prediction

print("\n[TEST] Demarrage du Banc d'Essai (Dyno-Test) de la prediction...\n")
try:
    result = get_prediction()
    print("[TEST] Succes ! Voici la reponse enrichie retournee par l'API :")
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
except Exception as e:
    print(f"[TEST] Echec du test : {e}")
    import traceback
    traceback.print_exc()
