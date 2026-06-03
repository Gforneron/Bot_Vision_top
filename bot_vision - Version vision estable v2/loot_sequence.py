import pyautogui
import time


# Contador de personaje actual (0=pj1, 1=pj2, 2=pj3), se rota en cada ejecución
_current_pj = 0

# Coordenadas de cada personaje
PJ_COORDS = [
    (239, 453),  # pj1
    (502, 406),  # pj2
    (713, 438),  # pj3
]


def short_click():
    pyautogui.mouseDown()
    time.sleep(0.08)
    pyautogui.mouseUp()


def move_and_click(x, y):
    pyautogui.moveTo(x, y, duration=0.2)
    time.sleep(0.5)
    short_click()
    time.sleep(0.5)


def run_loot_sequence():
    global _current_pj

    # Paso 1: click en settings
    move_and_click(918, 582)

    # Paso 2
    move_and_click(462, 380)

    # Paso 3
    move_and_click(469, 368)

    # Paso 4: ir al siguiente personaje según el contador
    next_pj = (_current_pj + 1) % 3
    nx, ny = PJ_COORDS[next_pj]
    print(f"👤 Cambiando de pj{_current_pj + 1} → pj{next_pj + 1} ({nx}, {ny})")
    move_and_click(nx, ny)

    # Paso 5: confirmar
    move_and_click(326, 594)

    # Actualizar contador
    _current_pj = next_pj
    print(f"🔄 Próxima ejecución arrancará en pj{_current_pj + 1}")


if __name__ == "__main__":
    print("Ejecutando secuencia en 3 segundos...")
    time.sleep(3)
    run_loot_sequence()
    print("✅ Secuencia completada")