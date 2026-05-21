# 🎮 Aviator Prediction System

Un système de prédiction en temps réel pour le jeu Aviator utilisant la vision par ordinateur, la détection d'objets YOLO et l'apprentissage automatique.

> [!WARNING]
> ## 🛑 Avertissement de Non-Responsabilité (Disclaimer)
> Ce projet est développé à des fins **strictement éducatives, pédagogiques et de recherche technique**. 
> - **Aucune incitation au jeu :** Cette application n'a absolument pas vocation à encourager les jeux de hasard ou d'argent réel.
> - **Risques financiers :** Les jeux d'argent comportent des risques importants de dépendance et de pertes financières. 
> - **Absence de garantie :** Les modèles statistiques et de Deep Learning (Régression OLS, LSTM, etc.) fournissent des estimations probabilistes théoriques qui ne garantissent en aucun cas des gains futurs. N'utilisez pas ces informations pour des paris réels.

## 📋 Table des matières

- [Caractéristiques](#-caractéristiques)
- [Architecture](#-architecture)
- [Prérequis](#-prérequis)
- [Installation](#-installation)
- [Utilisation](#-utilisation)
- [Structure du projet](#-structure-du-projet)
- [Modules](#-modules)
- [Configuration](#-configuration)
- [Troubleshooting](#-troubleshooting)

## ✨ Caractéristiques

- **Capture d'écran en temps réel** : Capture vidéo 60 FPS avec `mss`
- **Détection YOLO** : Localisation des multiplicateurs avec YOLOv8
- **Reconnaissance optique de caractères (OCR)** : Extraction des valeurs de multiplicateurs via Tesseract
- **Stockage des données** : Base de données SQLite pour la sauvegarde historique
- **Prédictions intelligentes** : Régression polynomiale et analyse statistique
- **Dashboard Cockpit Interactif** : Visualisation haut de gamme avec Next.js et Tailwind CSS

## 🏗️ Architecture Technique Réseau

Le système fonctionne selon un modèle client-serveur moderne découplé :

```
Capture d'écran (60 FPS)
        ↓
    YOLO Détection → Localise les multiplicateurs
        ↓
    OCR Tesseract → Extrait les valeurs numériques
        ↓
    Dataset SQLite → Stocke l'historique de vol
        ↓
    Modèles Prédictifs → Calculs statistiques (MCO / Log-Normal / LSTM)
        ↓
    API REST (FastAPI) → Expose les données et prédictions (Port 8000)
        ↓
    Cockpit Dashboard (Next.js / React) → Rendu haut de gamme interactif (Port 3000)
```

## 📦 Prérequis

### Système d'exploitation

- **Windows 10/11** (recommandé)
- Python 3.10 ou supérieur

### Logiciels externes

1. **Tesseract-OCR** : Reconnaissance de texte
   - Télécharger depuis : https://github.com/UB-Mannheim/tesseract/wiki
   - Ajouter au PATH système ou configurer dans le code

2. **PyTorch** : Framework pour YOLO
   - GPU NVIDIA (optionnel mais recommandé pour performances)
   - CUDA 11.8+ si GPU

3. **Modèle YOLO** : Poids pré-entraînés
   - Location : `../runs/detect/only_multiplier_DET/weights/best.pt`
   - À entraîner ou télécharger selon votre config

## 🚀 Installation

### 1. Cloner le repository

```bash
cd "c:\Users\pierr\OneDrive\Desktop\vscode\aviator prediction"
```

### 2. Créer un environnement virtuel

```bash
python -m venv env
env\Scripts\activate  # Windows
# source env/bin/activate  # Linux/Mac
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer Tesseract

```bash
# Variable d'environnement (Windows)
setx TESSERACT_CMD "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Ou modifier dans `ocr_reader.py` :

```python
pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### 5. Vérifier le chemin du modèle YOLO

Éditer `detector_yolo.py` si nécessaire :

```python
model_path='../runs/detect/only_multiplier_DET/weights/best.pt'
```

## 📖 Utilisation

### Mode Principal - Prédiction en temps réel

```bash
python main.py
```

Cela va :

- ✅ Capturer l'écran en continu
- ✅ Détecter les multiplicateurs
- ✅ Extraire les valeurs par OCR
- ✅ Stocker dans la base de données
- ✅ Afficher les détections en live

**Contrôles** :

- `Q` : Quitter l'application

### Mode Dashboard Cockpit Moderne (API + Next.js)

Pour lancer le nouveau cockpit de contrôle interactif complet, démarrez les deux services suivants en parallèle :

#### 1. Démarrer le Serveur Backend (FastAPI)
```bash
# Activer l'environnement virtuel et lancer le serveur FastAPI
env\Scripts\activate
python -m uvicorn api.main:app --reload --port 8000
```
*L'API REST sera disponible sur `http://127.0.0.1:8000` et s'occupera d'interroger SQLite et de faire tourner les prédictions.*

#### 2. Démarrer le Serveur Frontend (Next.js / Tailwind CSS)
```bash
# Se déplacer dans le dossier du frontend et lancer le serveur de dev
cd web
npm run dev
```
*Le cockpit interactif et dynamique sera accessible à l'adresse **`http://localhost:3000`** avec rafraîchissement automatique en temps réel de l'API et mode simulateur intégré.*

## 📂 Structure du projet

```
aviator_prediction/
├── main.py                          # Point d'entrée de capture YOLO/OCR en direct
├── api.py                           # Démarreur rapide de l'API Backend
├── requirements.txt                 # Dépendances Python
├── README.md                        # Ce fichier
├── aviator_data.db                  # Base de données SQLite (généré)
│
├── api/                             # Répertoire du serveur FastAPI
│   ├── main.py                      # Orchestrateur API
│   ├── status.py                    # Endpoint statut base de données
│   ├── history.py                   # Endpoint historique des décollages
│   └── predict.py                   # Endpoint de calcul prédictif OLS & LSTM
│
├── web/                             # Répertoire du cockpit Next.js / Tailwind CSS
│   ├── src/app/page.js              # Orchestrateur réactif & Polling
│   └── src/app/components/          # Composants modulaires (Radar, Tendance, etc.)
│
├── Modules/                         # Cœur de traitement IA et Capture
│   ├── dataset.py                   # Gestion SQLite & CSV
│   ├── detector_yolo.py             # Détection de zone YOLOv8
│   ├── ocr_reader.py                # Extraction de texte par OCR Tesseract
│   ├── screen_capture.py            # Capture vidéo rapide à 60 FPS
│   └── train_predict.py             # Régression polynomiale MCO & Volatilité
│
└── YoloVision/                      # Configuration de vision par ordinateur
    ├── data.yaml                    # Config des classes YOLO
    ├── train.py                     # Script d'entraînement de modèle YOLO
    └── yolov8n.pt                   # Poids YOLO de base
```

## 🔧 Modules

### `screen_capture.py`

**Responsabilités** :

- Capture d'écran via `mss` à 60 FPS
- Conversion en images PIL
- Loop de capture avec callback

**Classes** :

- `ScreenCapture` : Gestion de la capture vidéo

```python
capture = ScreenCapture(monitor=1, fps=60)
capture.capture_loop(callback_function)
```

**Paramètres** :

- `monitor` : Index du moniteur (1 = principal)
- `fps` : Fréquence d'images par seconde

---

### `detector_yolo.py`

**Responsabilités** :

- Détection d'objets avec YOLOv8
- Suivi des objets (tracking)
- Exploitation GPU/CPU automatique

**Classes** :

- `YOLODetector` : Modèle de détection

```python
detector = YOLODetector(model_path='best.pt')
detections = detector.detect(frame)  # Liste de détections
```

**Structure de détection** :

```python
{
    'bbox': (x1, y1, x2, y2),      # Boîte englobante
    'confidence': 0.95,             # Confiance de détection
    'label': 'multiplier',          # Classe détectée
    'track_id': 1                   # ID de suivi
}
```

**Paramètres YOLO** :

- `persist=True` : Active le suivi entre frames
- `conf=0.3` : Seuil de confiance
- `iou=0.5` : Intersection over Union

---

### `ocr_reader.py`

**Responsabilités** :

- Reconnaissance optique de caractères
- Extraction des valeurs numériques
- Prétraitement d'image

**Classes** :

- `OCRReader` : Lecteur Tesseract

```python
ocr = OCRReader()
multiplier = ocr.extract_multiplier(image, bbox)  # float
```

**Étapes** :

1. Découpage de la zone OCR (bbox)
2. Conversion en niveaux de gris
3. Seuillage OTSU automatique
4. Extraction Tesseract
5. Parsing regex du résultat

---

### `dataset.py`

**Responsabilités** :

- Gestion SQLite
- Import/export CSV
- Récupération des données

**Classes** :

- `Dataset` : Base de données des multiplicateurs

```python
dataset = Dataset('aviator_data.db')
dataset.add_entry(1.53)              # Ajoute une valeur
data = dataset.get_data()            # Récupère tout (DataFrame)
dataset.save_to_csv('export.csv')    # Exporte en CSV
dataset.load_from_csv('import.csv')  # Importe depuis CSV
```

**Schema SQLite** :

```sql
CREATE TABLE multipliers (
    id INTEGER PRIMARY KEY,
    timestamp TEXT,
    multiplier REAL
)
```

---

### `train_predict.py`

**Responsabilités** :

- Analyse statistique des séries temporelles
- Prédictions par régression
- Calcul d'intervalles de confiance

**Classes** :

- `Predictor` : Modèle de prédiction

```python
predictor = Predictor(window=50)
results = predictor.predict_next(dataframe)
```

**Méthodes** :

1. `analyze_data(df)` : Moyennes mobiles simples
   - Fenêtre : 50 dernières valeurs
   - Sortie : moyenne, écart-type, IC

2. `predict_next(df)` : Régression polynomiale (deg=2)
   - Utilise : 100 derniers points
   - Modèle : Y = a*X² + b*X + c
   - IC : ±1.96 × std(résidus)

**Résultats** :

```python
{
    'rolling_mean': 1.45,
    'rolling_std': 0.32,
    'prediction': 1.52,
    'confidence_interval': (1.20, 1.84)
}
```

---

### `main.py` (AviatorPredictor)

**Responsabilités** :

- Orchestration système complet
- Gestion état du round
- Affichage vidéo avec OpenCV

**Classes** :

- `AviatorPredictor` : Système principal

```python
app = AviatorPredictor()
app.run()  # Lance la boucle capure/traitement
```

**État du Round** :

```python
{
    'active': bool,                 # Multiplicateur visible?
    'multiplier_bbox': tuple,       # Boîte englobante
    'last_multiplier_frame': image,  # Frame du multiplicateur
    'ocr_done': bool,               # OCR exécuté?
    'last_seen_time': float         # Timestamp dernière détection
}
```

**Flux de traitement** :

1. Capture frame
2. Détection YOLO → active = True
3. Attente 2 secondes après disparition
4. Exécute OCR sur frame enregistrée
5. Ajoute à la base de données
6. Affiche avec détections entourées

**Paramètres clés** :

- `OCR_DELAY_SECONDS = 2.0` : Délai avant OCR après disparition
- `DISPLAY_WIDTH = 800` : Largeur fenêtre affichage
- `DISPLAY_HEIGHT = 600` : Hauteur fenêtre affichage

---

### `api/main.py` (FastAPI Server)

**Responsabilités** :

- Exposition d'une API REST hautes performances pour alimenter le Cockpit.
- Calcul en temps réel des statistiques et de la volatilité logarithmique.
- Modélisation dynamique du prochain crash via OLS & réseaux de neurones LSTM.

**Points d'entrée de l'API** :

- `GET /api/status` : Renvoie la santé du serveur et le nombre d'entrées SQLite.
- `GET /api/history` : Distribue les 50 derniers vols capturés pour affichage graphique.
- `GET /api/predict` : Calcule et renvoie la prédiction du prochain crash, le cashout de sécurité et l'écart-type.


## ⚙️ Configuration

### Variables d'environnement importantes

#### Tesseract OCR

```bash
# Windows PowerShell
$env:TESSERACT_CMD = 'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Windows CMD
setx TESSERACT_CMD "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

#### PyTorch GPU (optionnel)

```bash
# Si vous avez une GPU NVIDIA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Paramètres ajustables

**Dans `main.py`** :

```python
OCR_DELAY_SECONDS = 2.0          # Délai avant OCR
DISPLAY_WIDTH = 800              # Fenêtre affichage
DISPLAY_HEIGHT = 600
```

**Dans `detector_yolo.py`** :

```python
conf=0.3                         # Seuil confiance détection
iou=0.5                          # IoU pour NMS
```

**Dans `train_predict.py`** :

```python
window=50                        # Taille fenêtre mobile
degree=2                         # Degré polynôme
```

**Dans `screen_capture.py`** :

```python
monitor=1                        # Index moniteur
fps=60                          # Fréquence capture
```

## 🐛 Troubleshooting

### ❌ Error: "tesseract is not installed"

**Solution** :

1. Télécharger Tesseract depuis https://github.com/UB-Mannheim/tesseract/wiki
2. Installer avec options "Add to PATH"
3. Ou configurer manuellement :

```python
import pytesseract
pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### ❌ Error: CUDA not available (GPU)

**Solution** :

- Le système basculera automatiquement sur CPU
- Pour utiliser GPU : `pip install torch --index-url https://download.pytorch.org/whl/cu118`
- Vérifier : `python -c "import torch; print(torch.cuda.is_available())"`

### ❌ Pas de détections YOLO

**Vérifier** :

1. Chemin du modèle : `detector_yolo.py` ligne 7
2. Format image : YOLOv8 accepte BGR (OpenCV)
3. Seuil confiance : augmenter `conf=0.3` si détections manquantes


### ❌ Performance lente / GPU pas utilisé

**Optimisations** :

```python
# Dans detector_yolo.py
self.model.to('cuda')  # Force GPU
results = self.model(image, half=True)  # Precision FP16

# Dans main.py
# Réduire FPS si nécessaire
monitor = ScreenCapture(fps=30)  # Au lieu de 60
```

### ❌ No module named 'Modules'

**Solution** :

```bash
# S'assurer d'être dans le bon répertoire
cd "C:\Users\pierr\OneDrive\Desktop\vscode\aviator prediction"

# Vérifier PYTHONPATH
python -c "import sys; print(sys.path)"
```

### ❌ Database locked

**Solution** :

```bash
# Fermer tous les processus
taskkill /F /IM python.exe

# Ou supprimer et recréer (perdra données)
rm aviator_data.db
python main.py
```

---

## 📊 Exemple d'utilisation complète

```bash
# Terminal 1 : Lancer la capture d'écran & l'OCR en direct
python main.py

# Terminal 2 : Lancer l'API FastAPI Python
python -m uvicorn api.main:app --reload --port 8000

# Terminal 3 : Lancer le Cockpit Next.js
cd web
npm run dev
```

Puis ouvrir **`http://localhost:3000`** pour accéder au centre de contrôle et aux prédictions en direct !

## 🔍 Vers futur

- [ ] Interface GUI native (PyQt/Tkinter)
- [ ] Modèles prédictifs avancés (LSTM, GRU)
- [ ] Multi-GPU support
- [ ] Export des prédictions API REST
- [ ] Alertes temps réel
- [ ] Tests unitaires complets
- [ ] Docker container

## 📝 Licence

Projet personnel - Tous droits réservés

## 👨‍💻 Auteur

Développé pour l'analyse du jeu Aviator

---

**Dernière mise à jour** : Février 2026
**Version Python** : 3.10+
**Framework** : Next.js (React) + FastAPI + Tailwind CSS + YOLOv8 + PyTorch
