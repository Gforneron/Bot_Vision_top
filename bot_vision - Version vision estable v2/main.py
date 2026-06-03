# main.py
import cv2
import time
import threading
import pyautogui

from capture import ScreenCapture
from vision import detect_enemy
from tracker import EnemyTracker
from mouse import MouseController
from loot_sequence import run_loot_sequence
from attack import short_click, attack_sequence, skill_loop


# ---------------- CONFIGURACIÓN ----------------
GAME_REGION = {
    "top": 40,
    "left": 0,
    "width": 1240,
    "height": 800
}

WINDOW_NAME = "TRACKER"
TARGET_Y_OFFSET = 40

# Estados del bot
STATE_IDLE      = "IDLE"
STATE_ATTACKING = "ATTACKING"
STATE_LOOTING   = "LOOTING"


# -------- LOOP PRINCIPAL --------

def main():
    cap     = ScreenCapture(region=GAME_REGION)
    tracker = EnemyTracker(min_frames=5, max_misses=10)
    mouse   = MouseController(move_interval=0.05)

    state          = STATE_IDLE
    attack_thread  = None
    skill_thread   = None
    current_target = None
    last_known_target = None
    idle_since     = time.time()

    def get_target_pos():
        return current_target

    def is_attacking():
        return state == STATE_ATTACKING

    # Ventana de debug
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, 640, 360)
    cv2.moveWindow(WINDOW_NAME, 450, 900)

    print("✅ Bot iniciado — buscando enemigos...")

    while True:
        frame  = cap.grab()
        status = tracker.update(detect_enemy(frame))
        overlay = frame.copy()

        # ── Actualizar posición del target ──
        if status["confirmed"]:
            cx, cy = status["center"]
            current_target = (cx, cy + TARGET_Y_OFFSET)
            last_known_target = current_target
        else:
            current_target = None

        # ════════════════ MÁQUINA DE ESTADOS ════════════════

        if state == STATE_IDLE:
            if status["confirmed"]:
                print("🎯 Target detectado → iniciando ataque")
                idle_since = time.time()
                state = STATE_ATTACKING
                attack_thread = threading.Thread(
                    target=attack_sequence,
                    args=(mouse, get_target_pos),
                    daemon=True
                )
                attack_thread.start()
                skill_thread = threading.Thread(
                    target=skill_loop,
                    args=(mouse, get_target_pos, is_attacking),
                    daemon=True
                )
                skill_thread.start()
            elif time.time() - idle_since >= 40:
                print("⏰ Sin target por 40 segundos → click de reactivación")
                pyautogui.moveTo(666, 366, duration=0.2)
                time.sleep(0.1)
                short_click()
                idle_since = time.time()

        elif state == STATE_ATTACKING:
            if current_target:
                mouse.move_to(current_target[0], current_target[1])

            if attack_thread and not attack_thread.is_alive():
                if not status["confirmed"]:
                    print("💀 Enemigo muerto → looteando")
                    state = STATE_LOOTING
                    pyautogui.moveTo(626, 326, duration=0.3)
                    time.sleep(2)
                    pyautogui.hotkey("ctrl", "a")
                    time.sleep(2)
                    print("🏃 Volviendo a posición de retorno")
                    pyautogui.moveTo(188, 366, duration=0.3)
                    time.sleep(0.1)
                    short_click()
                    print("⏳ Esperando 5s antes de secuencia de cambio de pj...")
                    mouse.paused = True
                    time.sleep(5)
                    print("🎁 Ejecutando cambio de pj...")
                    run_loot_sequence()
                    print("⏳ Esperando 2s para que cargue la cuenta...")
                    time.sleep(2)
                    mouse.paused = False
                    idle_since = time.time()
                    state = STATE_IDLE
                    print("🔄 Reactivando bucle — buscando enemigo...")

        # ════════════════════════════════════════════════════

        # ── Overlay visual ──
        color_map = {
            STATE_IDLE:      ((0, 255, 255), "BUSCANDO TARGET..."),
            STATE_ATTACKING: ((0, 255, 0),   "ATACANDO"),
            STATE_LOOTING:   ((255, 165, 0), "LOOTEANDO"),
        }
        color, label = color_map[state]

        if status["confirmed"]:
            x, y, w, h = status["bbox"]
            tx, ty = current_target
            cv2.rectangle(overlay, (x, y), (x + w, y + h), color, 2)
            cv2.circle(overlay, (tx, ty), 5, (255, 0, 0), -1)

        cv2.putText(overlay, label, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(overlay, f"Estado: {state}", (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        cv2.imshow(WINDOW_NAME, overlay)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cv2.destroyAllWindows()
    print("🛑 Bot detenido")


if __name__ == "__main__":
    main()