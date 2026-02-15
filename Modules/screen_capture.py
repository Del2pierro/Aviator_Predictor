import mss
import numpy as np
from PIL import Image
import time

class ScreenCapture:
    def __init__(self, monitor=1, fps=60):
        self.monitor = monitor
        self.fps = fps
        self.sct = mss.mss()

    def capture_screen(self):
        """Capture the screen and return as PIL Image."""
        screenshot = self.sct.grab(self.sct.monitors[self.monitor])
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        return img

    def capture_loop(self, callback):
        """Run capture loop, calling callback with each frame."""
        interval = 1 / self.fps
        while True:
            start_time = time.time()
            frame = self.capture_screen()
            callback(frame)
            elapsed = time.time() - start_time
            if elapsed < interval:
                time.sleep(interval - elapsed)