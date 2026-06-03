import pyautogui, time
time.sleep(3)
while True:
    x, y = pyautogui.position()
    print(f"x={x}, y={y}")
    time.sleep(1)