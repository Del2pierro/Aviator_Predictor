from ultralytics import YOLO
import cv2
import numpy as np
import torch
import os

class YOLODetector:
    def __init__(self, model_path=None, device=None):
        # Choisir automatiquement le device
        self.device = device if device else ('cuda:0' if torch.cuda.is_available() else 'cpu')
        
        # If no model_path provided, use the default location relative to this file
        if model_path is None:
            module_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(module_dir, "..", "YoloVision", "only_multiplier_DET", "weights", "best.pt")
            model_path = os.path.abspath(model_path)
        
        self.model = YOLO(model_path)
        self.model.to(self.device)  # Force inference sur le bon device

    def detect(self, image):
        """Detect and track objects in the image. Returns list of detections with track IDs."""
        results = self.model.track(
            image, 
            persist=True,
            tracker="bytetrack.yaml",
            conf=0.3,
            iou=0.5
        )

        detections = []
        for result in results:
            if result.boxes is None:
                continue

            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0].cpu().numpy())

                if conf < 0.3:
                    continue

                cls = int(box.cls[0].cpu().numpy())
                label = self.model.names[cls]
                track_id = box.id.item() if box.id is not None else None

                detections.append({
                    'bbox': (x1, y1, x2, y2),
                    'confidence': conf,
                    'label': label,
                    'track_id': track_id
                })

        return detections


    def get_multiplier_bbox(self, detections):
        """Extract bounding box for multiplier if detected."""
        for det in detections:
            if det['label'].lower() == 'multiplier':  # en minuscule pour sécurité
                return det['bbox']
        return None
