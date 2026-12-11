"""Третий уровень: большой второй этаж корпуса ИРИТ-РТФ."""

import pygame

from game.entities.ambient_npc import AmbientNPC
from game.entities.collectible import Collectible
from game.entities.distractor import Distractor
from game.entities.secret import HiddenCache
from game.services.asset_manager import AssetManager
from game.world.base_level import BaseLevel


class UpperFloorLevel(BaseLevel):
    """Второй этаж с двумя блоками, переходом и аудиториями Р-2XX.

    Это игровая адаптация ранее обсуждавшейся схемы: сохранены два блока,
    длинные коридоры и связующий холл, а геометрия упрощена для удобного
    перемещения и читаемости на экране.
    """

    WORLD_SIZE = (2304, 1480)
    TILE_SIZE = 48

    ROOM_COLOR = (225, 232, 236)
    ROOM_BORDER = (91, 103, 111)
    WALL = (48, 61, 78)
    TEXT = (52, 65, 78)
    DOOR = (174, 151, 116)

    def __init__(self) -> None:
        super().__init__(
            title="Корпус ИРИТ-РТФ — 2 этаж",
            time_limit=390.0,
            player_start_position=(425, 1150),
            world_size=self.WORLD_SIZE,
        )

        # Два вертикальных блока соединены широким переходом в нижней части.
        self.block_a_corridor = pygame.Rect(360, 70, 150, 1040)
        self.block_b_corridor = pygame.Rect(1600, 330, 150, 780)
        self.connector = pygame.Rect(360, 1070, 1390, 170)
        self.central_core = pygame.Rect(850, 70, 350, 970)
        self.lecture_hall = pygame.Rect(1225, 85, 335, 205)
        self.laboratory = pygame.Rect(1810, 85, 380, 205)
        self.entrance_area = pygame.Rect(360, 1240, 250, 105)

        self.classrooms: list[tuple[pygame.Rect, str, str]] = []
        self.obstacles: list[pygame.Rect] = []

        # Блок А: аудитории по обе стороны длинного коридора.
        block_a_left = [f"Р-{number}" for number in range(201, 224, 2)]
        block_a_right = [f"Р-{number}" for number in range(202, 225, 2)]
        for index, room_name in enumerate(block_a_left):
            self._add_classroom(
                pygame.Rect(75, 92 + index * 82, 265, 75), room_name, "right"
            )
        for index, room_name in enumerate(block_a_right):
            self._add_classroom(
                pygame.Rect(530, 92 + index * 82, 285, 75), room_name, "left"
            )

        # Блок Б: лабораторные и учебные аудитории.
        block_b_left = ["Р-246", "Р-244", "Р-242", "Р-240", "Р-238", "Р-236"]
        block_b_right = ["Р-245", "Р-243", "Р-241", "Р-239", "Р-237", "Р-235"]
        for index, room_name in enumerate(block_b_left):
            self._add_classroom(
                pygame.Rect(1225, 355 + index * 112, 345, 102), room_name, "right"
            )
        for index, room_name in enumerate(block_b_right):
            self._add_classroom(
                pygame.Rect(1780, 355 + index * 112, 410, 102), room_name, "left"
            )

        # Границы этажа и центральное техническое ядро.
        self.outer_walls = [
            pygame.Rect(42, 42, 2220, 24),
            pygame.Rect(42, 66, 24, 1278),
            pygame.Rect(2238, 66, 24, 1278),
            pygame.Rect(42, 1344, 300, 24),
            pygame.Rect(630, 1344, 1632, 24),
        ]
        self.central_wall = self.central_core.copy()
        self.obstacles.extend([self.central_wall, *self.outer_walls])

        # Две крупные аудитории наверху блока Б. Дверные проёмы оставлены
        # визуально, а сами помещения пока оформлены как закрытые комнаты.
        self.obstacles.extend([self.lecture_hall.copy(), self.laboratory.copy()])

        # Лестничные площадки, скамейки и стенды в общих пространствах.
        self.stair_a = pygame.Rect(395, 965, 78, 82)
        self.stair_b = pygame.Rect(1635, 965, 82, 82)
        self.bench_a = pygame.Rect(650, 1130, 145, 42)
        self.bench_b = pygame.Rect(1260, 1130, 145, 42)
        self.notice_board = pygame.Rect(890, 1110, 46, 72)
        self.obstacles.extend([self.stair_a, self.stair_b, self.bench_a, self.bench_b, self.notice_board])

        self.collectibles = [
            Collectible("lab_report", "Отчёт по лабораторной", (430, 245), (75, 135, 190), "О"),
            Collectible("lecture_slides", "Слайды лекции", (430, 735), (85, 155, 110), "С"),
            Collectible("circuit_notes", "Конспект по схемотехнике", (1670, 525), (190, 145, 75), "К"),
            Collectible("practice_task", "Практическое задание", (1670, 875), (170, 105, 145), "П"),
            Collectible("lab_key", "Ключ от лаборатории", (1480, 1150), (105, 145, 185), "К"),
        ]

        self.npcs = [
            AmbientNPC(
                "Студенты после пары", (520, 1150),
                [
                    "После лекции лучше сразу разобрать конспект — потом будет проще.",
                    "В лабораторной Р-232 сегодня много интересного. Не опаздывай!",
                ],
            ),
            AmbientNPC(
                "Ребята у перехода", (1490, 1150),
                [
                    "На втором этаже ищи аудитории Р-2XX.",
                    "Не отвлекайся надолго: таймер всё ещё идёт!",
                ],
            ),
        ]

        self.distractors = [
            Distractor(
                "lab_group", "Компания у лаборатории", (1670, 410), (175, 105, 145), "!",
                "Ребята обсуждают лабораторную. Разговор затягивается!",
                radius=94.0, cooldown=8.0,
            ),
            Distractor(
                "coffee_machine", "Кофейный автомат", (700, 1150), (155, 115, 75), "К",
                "Кофе пахнет слишком заманчиво. Перерыв становится длиннее!",
                radius=96.0, cooldown=8.5,
            ),
            Distractor(
                "printer", "Очередь к принтеру", (430, 570), (95, 145, 165), "П",
                "Принтер снова зажевал бумагу. Приходится ждать!",
                radius=88.0, cooldown=7.5,
            ),
            Distractor(
                "chat", "Разговор в холле", (1120, 1160), (175, 125, 90), "…",
                "Обсуждение пары незаметно превращается в долгий разговор.",
                radius=100.0, cooldown=8.0,
            ),
            Distractor(
                "phone_notification", "Уведомления", (1880, 1120), (100, 145, 125), "☎",
                "Телефон вибрирует. Кажется, там что-то важное!",
                radius=88.0, cooldown=8.0,
            ),
        ]

        self.secret = HiddenCache(
            position=(1010, 1160),
            reward_seconds=35.0,
            discovery_radius=92.0,
            interaction_radius=46.0,
        )

        self._room_font = pygame.font.SysFont("arial", 15, bold=True)
        self._small_font = pygame.font.SysFont("arial", 19, bold=True)
        self._large_font = pygame.font.SysFont("arial", 26, bold=True)
        self._special_font = pygame.font.SysFont("arial", 21, bold=True)
        self._floor_layer = AssetManager.build_tile_layer(
            self.world_size,
            [self.block_a_corridor, self.block_b_corridor, self.connector],
            [
                "environment/tiles/hall_tile_01.png",
                "environment/tiles/hall_tile_02.png",
                "environment/tiles/hall_tile_03.png",
                "environment/tiles/hall_tile_04.png",
            ],
            tile_size=self.TILE_SIZE,
            base_color=(42, 51, 65),
        )

    def _add_classroom(self, rect: pygame.Rect, room_name: str, door_side: str) -> None:
        self.classrooms.append((rect, room_name, door_side))
        self.obstacles.append(rect.copy())

    def draw(
        self,
        screen: pygame.Surface,
        elapsed_time: float = 0.0,
        player_rect: pygame.Rect | None = None,
    ) -> None:
        screen.blit(self._floor_layer, (0, 0))
        self._draw_corridor(screen, self.block_a_corridor)
        self._draw_corridor(screen, self.block_b_corridor)
        self._draw_corridor(screen, self.connector)
        self._draw_entrance(screen)

        pygame.draw.rect(screen, (65, 77, 91), self.central_core)
        pygame.draw.rect(screen, self.WALL, self.central_core, width=8)
        self._draw_special_room(screen, self.lecture_hall, "ЛЕКЦИОННАЯ · Р-230")
        self._draw_special_room(screen, self.laboratory, "ЛАБОРАТОРИЯ · Р-232")

        for wall in self.outer_walls:
            pygame.draw.rect(screen, self.WALL, wall)
        self._draw_classrooms(screen)
        self._draw_building_labels(screen)
        self._draw_common_areas(screen)

        for npc in self.npcs:
            npc.draw(screen, elapsed_time, player_rect)

        for distractor in self.distractors:
            distractor.draw(screen, elapsed_time)
        if self.secret is not None and player_rect is not None:
            self.secret.draw(screen, player_rect, elapsed_time)
        for item in self.collectibles:
            item.draw(screen, elapsed_time)

    def _draw_corridor(self, screen: pygame.Surface, rect: pygame.Rect) -> None:
        """Рисует контур прохода поверх кэшированного изображения пола."""
        pygame.draw.rect(screen, self.WALL, rect, width=8)

    def _draw_entrance(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, (132, 145, 153), self.entrance_area)
        pygame.draw.rect(screen, self.WALL, self.entrance_area, width=7)
        for step in range(4):
            y = self.entrance_area.y + 48 + step * 12
            pygame.draw.line(
                screen, (205, 211, 210),
                (self.entrance_area.x + 45, y),
                (self.entrance_area.right - 45, y), 3,
            )

    def _draw_special_room(self, screen: pygame.Surface, rect: pygame.Rect, title: str) -> None:
        pygame.draw.rect(screen, (198, 211, 216), rect, border_radius=8)
        pygame.draw.rect(screen, self.WALL, rect, width=8, border_radius=8)
        label = self._special_font.render(title, True, self.TEXT)
        screen.blit(label, label.get_rect(center=(rect.centerx, rect.y + 35)))
        for index in range(3):
            desk = pygame.Rect(rect.x + 35 + index * 92, rect.y + 95, 65, 34)
            pygame.draw.rect(screen, (124, 103, 83), desk, border_radius=4)
            AssetManager.blit_stretched(
                screen, "environment/furniture/wood_surface.png", desk.inflate(-3, -3)
            )

    def _draw_classrooms(self, screen: pygame.Surface) -> None:
        for rect, room_name, door_side in self.classrooms:
            pygame.draw.rect(screen, self.ROOM_COLOR, rect)
            pygame.draw.rect(screen, self.ROOM_BORDER, rect, width=3)
            label = self._room_font.render(room_name, True, self.TEXT)
            screen.blit(label, label.get_rect(center=rect.center))
            door_y = rect.centery - 11
            door_x = rect.right - 4 if door_side == "right" else rect.left - 2
            pygame.draw.rect(screen, self.DOOR, (door_x, door_y, 7, 22))

    def _draw_building_labels(self, screen: pygame.Surface) -> None:
        label_a = self._large_font.render("БЛОК А · 2 ЭТАЖ", True, (230, 235, 242))
        label_b = self._large_font.render("БЛОК Б · 2 ЭТАЖ", True, (230, 235, 242))
        screen.blit(label_a, label_a.get_rect(center=(430, 42)))
        screen.blit(label_b, label_b.get_rect(center=(1675, 300)))
        core_label = self._small_font.render("ТЕХНИЧЕСКАЯ ЗОНА", True, (180, 190, 205))
        screen.blit(core_label, core_label.get_rect(center=self.central_core.center))

    def _draw_common_areas(self, screen: pygame.Surface) -> None:
        for stairs, label_text in (
            (self.stair_a, "1 ЭТАЖ"),
            (self.stair_b, "1 ЭТАЖ"),
        ):
            pygame.draw.rect(screen, (139, 128, 116), stairs, border_radius=5)
            pygame.draw.rect(screen, (63, 70, 79), stairs, width=3, border_radius=5)
            for y in range(stairs.y + 12, stairs.bottom, 14):
                pygame.draw.line(
                    screen, (225, 218, 204),
                    (stairs.x + 8, y), (stairs.right - 8, y), 2,
                )
            label = self._room_font.render(label_text, True, (245, 239, 225))
            screen.blit(label, label.get_rect(center=(stairs.centerx, stairs.bottom + 14)))

        for bench in (self.bench_a, self.bench_b):
            pygame.draw.rect(screen, (119, 94, 72), bench, border_radius=6)
            AssetManager.blit_stretched(
                screen, "environment/furniture/wood_surface.png", bench.inflate(-4, -4)
            )
            pygame.draw.rect(screen, (71, 61, 55), bench, width=3, border_radius=6)

        pygame.draw.rect(screen, (92, 113, 127), self.notice_board, border_radius=4)
        pygame.draw.rect(screen, (45, 59, 73), self.notice_board, width=3, border_radius=4)
        entrance = self._small_font.render("ВХОД В КОРПУС", True, (235, 238, 242))
        screen.blit(entrance, entrance.get_rect(center=(485, 1320)))
