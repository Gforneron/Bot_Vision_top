# capture.py
import mss
import numpy as np


class ScreenCapture:
    def __init__(self, region=None):
        """
        region: dict con keys -> top, left, width, height
        Si region es None, captura la pantalla principal completa
        """
        self.sct = mss.mss()
        self.region = region

    def grab(self):
        monitor = self.region if self.region else self.sct.monitors[1]
        frame = self.sct.grab(monitor)

        # mss entrega BGRA → dejamos BGR (OpenCV)
        img = np.array(frame)[:, :, :3]
        return img
    
    