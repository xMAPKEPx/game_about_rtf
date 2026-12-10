"""Общие настройки игры.

Здесь находятся только константы, которые используются в нескольких
частях проекта. Это позволяет менять параметры в одном месте.
"""

# Окно и игровой цикл.
WINDOW_WIDTH = 960
WINDOW_HEIGHT = 540
WINDOW_SIZE = (WINDOW_WIDTH, WINDOW_HEIGHT)
WINDOW_TITLE = "Зачёт или жизнь? — ИРИТ-РТФ"
FPS = 60
MAX_DELTA_TIME = 0.1  # Ограничиваем dt после зависания/перетаскивания окна.

# Цвета интерфейса (RGB).
BACKGROUND_COLOR = (28, 32, 48)
PANEL_COLOR = (48, 55, 78)
BUTTON_COLOR = (80, 120, 190)
BUTTON_HOVER_COLOR = (105, 150, 220)
TEXT_COLOR = (245, 245, 250)
MUTED_TEXT_COLOR = (185, 192, 210)

# Параметры персонажа.
PLAYER_SPEED = 230.0  # Пикселей в секунду.
PLAYER_SIZE = (30, 42)
PLAYER_START_POSITION = (465, 300)
PLAYER_SHIRT_COLOR = (90, 155, 220)
PLAYER_SKIN_COLOR = (245, 197, 160)
PLAYER_HAIR_COLOR = (75, 48, 40)

# Цвета игрового мира.
ROOM_BACKGROUND_COLOR = (37, 43, 59)
FLOOR_COLOR_A = (190, 169, 137)
FLOOR_COLOR_B = (180, 158, 127)
WALL_COLOR = (83, 91, 112)
BED_COLOR = (113, 92, 145)
DESK_COLOR = (132, 91, 57)
FURNITURE_BORDER_COLOR = (65, 53, 49)
