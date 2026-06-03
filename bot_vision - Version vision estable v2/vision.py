# vision.py
import cv2
import numpy as np


# ── Zonas de UI a ignorar (coordenadas relativas al GAME_REGION) ──────────────
# Resolución del juego: 936x600
# Zona 1: HUD arriba izquierda (íconos junto al HP del personaje)
UI_ZONES = [
    (0, 0,   260, 90),   # (x1, y1, x2, y2) — arriba izquierda
    (800, 540, 936, 600), # abajo derecha — botones de configuración
]


def apply_ui_mask(frame):
    """Pinta de negro las zonas de UI para que no sean detectadas."""
    frame = frame.copy()
    for (x1, y1, x2, y2) in UI_ZONES:
        frame[y1:y2, x1:x2] = 0
    return frame


def to_hsv(bgr_img):
    return cv2.cvtColor(bgr_img, cv2.COLOR_BGR2HSV)


def mask_violet(hsv_img):
    lower_violet = np.array([125, 80, 80])
    upper_violet = np.array([165, 255, 255])
    mask = cv2.inRange(hsv_img, lower_violet, upper_violet)
    return mask


def mask_red(hsv_img):
    lower_red1 = np.array([0, 120, 120])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 120, 120])
    upper_red2 = np.array([179, 255, 255])
    mask1 = cv2.inRange(hsv_img, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv_img, lower_red2, upper_red2)
    return cv2.bitwise_or(mask1, mask2)


def clean_mask(mask):
    kernel = np.ones((3, 3), np.uint8)
    return cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)


def find_largest_blob(mask):
    contours, _ = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    if not contours:
        return None

    largest = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest)

    if area < 50:
        return None

    x, y, w, h = cv2.boundingRect(largest)
    cx = x + w // 2
    cy = y + h // 2

    return {
        "area": area,
        "bbox": (x, y, w, h),
        "center": (cx, cy),
        "contour": largest
    }


def has_health_bar(hsv_img, violet_blob):
    x, y, w, h = violet_blob["bbox"]

    check_y1 = y + h
    check_y2 = y + h + 25
    check_x1 = x
    check_x2 = x + w

    height, width, _ = hsv_img.shape
    check_y2 = min(check_y2, height)
    check_x2 = min(check_x2, width)

    roi = hsv_img[check_y1:check_y2, check_x1:check_x2]
    if roi.size == 0:
        return False

    red_pixels = cv2.countNonZero(mask_red(roi))
    return red_pixels > 20


def detect_enemy(bgr_frame):
    """
    Detecta un enemigo violeta y confirma si está vivo.
    Ignora zonas de UI definidas en UI_ZONES.
    """
    bgr_frame = apply_ui_mask(bgr_frame)

    hsv = to_hsv(bgr_frame)
    violet_mask = mask_violet(hsv)
    violet_clean = clean_mask(violet_mask)
    blob = find_largest_blob(violet_clean)

    if not blob:
        return {
            "detected": False,
            "alive": False,
            "center": None,
            "bbox": None,
            "area": 0
        }

    alive = has_health_bar(hsv, blob)

    return {
        "detected": True,
        "alive": alive,
        "center": blob["center"],
        "bbox": blob["bbox"],
        "area": blob["area"]
    }