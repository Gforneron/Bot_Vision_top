# main.py
import time
import pyautogui

# -------- CLICK CORTO SEGURO --------

def short_click():
    """
    Click controlado: mouseDown + sleep 80ms + mouseUp.
    Evita que el juego lo interprete como 'mantener presionado'
    y dispare el auto-run.
    """
    pyautogui.mouseDown()
    time.sleep(0.08)
    pyautogui.mouseUp()


# -------- SECUENCIA DE ATAQUE (corre en hilo separado) --------

def attack_sequence(mouse_ctrl, get_target_pos):
    """
    Ejecuta la secuencia de ataque mientras el mouse sigue al target.
    get_target_pos: función que devuelve (x, y) actual del target, o None
    """

    def move_while_waiting(seconds):
        """Sigue moviendo el mouse al target durante una espera."""
        end = time.time() + seconds
        while time.time() < end:
            pos = get_target_pos()
            if pos:
                mouse_ctrl.move_to(pos[0], pos[1], force=True)
            time.sleep(0.05)

    # ── Paso 1: F1 ──
    # Mover al target primero, asegurarse que el mouse está quieto,
    # luego presionar F1 y esperar a que el juego lo procese
    pos = get_target_pos()
    if pos:
        mouse_ctrl.move_to(pos[0], pos[1], force=True)
    time.sleep(0.1)                  # pequeña pausa antes de F1
    pyautogui.keyDown("f1")
    time.sleep(0.05)
    pyautogui.keyUp("f1")
    move_while_waiting(0.5)          # 0.5s esperando que F1 tenga efecto
    short_click()                    # click corto (no dispara auto-run)

    # ── Paso 2: esperar 2s ──
    move_while_waiting(1.0)

    # ── Paso 3: F2 → click → click (último dispara auto) ──
    pos = get_target_pos()
    if pos:
        mouse_ctrl.move_to(pos[0], pos[1], force=True)
    time.sleep(0.1)
    pyautogui.keyDown("f2")
    time.sleep(0.05)
    pyautogui.keyUp("f2")
    move_while_waiting(0.5)
    short_click()
    move_while_waiting(0.5)
    short_click()                    # este dispara el auto por mecánica del juego


# -------- LOOP DE HABILIDADES (corre en hilo separado) --------

F1_COOLDOWN = 11.0
F2_COOLDOWN = 9.0

def skill_loop(mouse_ctrl, get_target_pos, is_attacking):
    """
    Relanza F1 y F2 independientemente según sus cooldowns
    mientras haya target activo.
    is_attacking: función que devuelve True si el bot sigue en STATE_ATTACKING
    """
    # Los timers arrancan desde cuando se usaron por primera vez
    # en attack_sequence. Le damos ese tiempo de gracia inicial.
    last_f1 = time.time()
    last_f2 = time.time()

    while is_attacking():
        now = time.time()
        pos = get_target_pos()

        if not pos:
            time.sleep(0.1)
            continue

        # ── F1 disponible ──
        if now - last_f1 >= F1_COOLDOWN:
            print("🔁 Re-lanzando F1")
            mouse_ctrl.move_to(pos[0], pos[1], force=True)
            time.sleep(0.1)
            pyautogui.keyDown("f1")
            time.sleep(0.05)
            pyautogui.keyUp("f1")
            time.sleep(0.5)
            pos = get_target_pos()
            if pos:
                mouse_ctrl.move_to(pos[0], pos[1], force=True)
            short_click()
            last_f1 = time.time()

        # ── F2 disponible ──
        if now - last_f2 >= F2_COOLDOWN:
            print("🔁 Re-lanzando F2")
            pos = get_target_pos()
            if pos:
                mouse_ctrl.move_to(pos[0], pos[1], force=True)
            time.sleep(0.1)
            pyautogui.keyDown("f2")
            time.sleep(0.05)
            pyautogui.keyUp("f2")
            time.sleep(0.5)
            pos = get_target_pos()
            if pos:
                mouse_ctrl.move_to(pos[0], pos[1], force=True)
            short_click()
            last_f2 = time.time()

        time.sleep(0.2)
