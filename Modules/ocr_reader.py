import pytesseract
import cv2
import numpy as np
from PIL import Image

class OCRReader:
    def __init__(self):
        # Configure tesseract if needed
        pass

    def extract_multiplier(self, image, bbox):
        """Extract multiplier value from image using OCR on bbox."""
        if bbox is None:
            return None
        x1, y1, x2, y2 = map(int, bbox)
        cropped = image.crop((x1, y1, x2, y2))
        # Preprocess for better OCR
        cropped = cv2.cvtColor(np.array(cropped), cv2.COLOR_RGB2GRAY)
        _, cropped = cv2.threshold(cropped, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        text = pytesseract.image_to_string(cropped, config='--psm 6')
        # Parse to float
        try:
            # Assume format like "1.23x" or "1.23"
            import re
            match = re.search(r'(\d+\.\d+)', text)
            if match:
                return float(match.group(1))
        except:
            pass
        return None