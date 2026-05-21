import logging
import time
import cv2
import numpy as np
import pyautogui

from Modules.screen_capture import ScreenCapture
from Modules.detector_yolo import YOLODetector
from Modules.ocr_reader import OCRReader
from Modules.dataset import Dataset
from Modules.train_predict import Predictor

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class AviatorPredictor:
    DISPLAY_WIDTH = 800
    DISPLAY_HEIGHT = 600
    OCR_DELAY_SECONDS = 2.0

    def __init__(self):
        self.capture = ScreenCapture()
        self.detector = YOLODetector()
        self.ocr = OCRReader()
        self.dataset = Dataset()
        self.predictor = Predictor()

        self.round_state = {
            "active": False,
            "multiplier_bbox": None,
            "last_multiplier_frame": None,
            "ocr_done": False,
            "last_seen_time": None
        }  

        # self.screen_width, self.screen_height = pyautogui.size()
        # cv2.namedWindow('Aviator Tracking', cv2.WINDOW_NORMAL)
        # cv2.moveWindow(
        #     'Aviator Tracking',
        #     (self.screen_width - self.DISPLAY_WIDTH) // 2,
        #     (self.screen_height - self.DISPLAY_HEIGHT) // 2
        # )

    def process_frame(self, frame):
        frame_cv = cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR)
        detections = self.detector.detect(frame_cv)

        multipliers = [d for d in detections if d['label'].lower() == 'multiplier']
        rs = self.round_state
        current_time = time.time()

        if multipliers:
            rs["multiplier_bbox"] = multipliers[0]["bbox"]
            rs["last_multiplier_frame"] = frame.copy()
            rs["last_seen_time"] = current_time
            rs["active"] = True
            rs["ocr_done"] = False
        else:
            rs["active"] = False
            if rs["multiplier_bbox"] is not None and rs["last_seen_time"] is not None:
                elapsed = current_time - rs["last_seen_time"]

                if elapsed >= self.OCR_DELAY_SECONDS and not rs["ocr_done"]:
                    multiplier = self.ocr.extract_multiplier(
                        rs["last_multiplier_frame"],
                        rs["multiplier_bbox"]
                    )

                    if multiplier is not None:
                        self.dataset.add_entry(multiplier)
                        logging.info(f"Multiplier collected: {multiplier}")

                    rs["ocr_done"] = True
                    rs["multiplier_bbox"] = None
                    rs["last_seen_time"] = None
                    rs["last_multiplier_frame"] = None

        # for det in detections:
        #     x1, y1, x2, y2 = map(int, det["bbox"])
        #     color = (255, 0, 0) if det["label"].lower() == "multiplier" else (0, 255, 0)
        #     cv2.rectangle(frame_cv, (x1, y1), (x2, y2), color, 2)
        #     cv2.putText(frame_cv, det["label"], (x1, y1 - 10),
        #                 cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        # status = "ROUND ACTIVE" if rs["active"] else "WAITING"
        # cv2.putText(frame_cv, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1,
        #             (0, 255, 0) if rs["active"] else (0, 0, 255), 2)

        # cv2.imshow("Aviator Tracking", frame_cv)
        # if cv2.waitKey(1) & 0xFF == ord('q'):
        #     cv2.destroyAllWindows()
        #     exit()

        return frame_cv

    def run(self):
        logging.info("Starting Aviator prediction system.")
        self.capture.capture_loop(self.process_frame)


if __name__ == "__main__":
    predictor = AviatorPredictor()
    predictor.run() 