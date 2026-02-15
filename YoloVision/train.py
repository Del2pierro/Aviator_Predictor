from ultralytics import YOLO

# Charger le modèle YOLOv8 de base (ou yolov8n.pt si tu veux le petit modèle)
model = YOLO("yolov8n.pt")  # 'n' = nano, rapide pour commencer

# Lancer l'entraînement
model.train(
    data="data.yaml",    # ton fichier YAML qui pointe sur data/train, data/valid
    epochs=50,           # nombre d'époques
    imgsz=640,           # taille des images
    batch=8,             # taille de batch (ajuster selon la RAM/VRAM)
    device='cpu',        # 0 pour GPU, 'cpu' si pas de GPU
    name="only_multiplier_DET"      # nom du modèle sauvegardé
)
