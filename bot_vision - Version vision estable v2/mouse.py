import pyautogui
import time


class MouseController:
    def __init__(self, move_interval=0.05, click_interval=0.3):
        self.move_interval = move_interval
        self.click_interval = click_interval
        self.last_move = 0
        self.last_click = 0
        self.paused = False

    def move_to(self, x, y, duration=0.05, force=False):
        if self.paused:
            return False

        now = time.time()
        if not force and (now - self.last_move < self.move_interval):
            return False

        pyautogui.moveTo(x, y, duration=duration)
        self.last_move = now
        return True

    def click(self):
        now = time.time()
        if now - self.last_click < self.click_interval:
            return False

        pyautogui.click()
        self.last_click = now
        return True