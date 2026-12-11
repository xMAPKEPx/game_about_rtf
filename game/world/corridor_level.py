"""Второй уровень: большой первый этаж корпуса ИРИТ-РТФ."""

import pygame

from game.entities.ambient_npc import AmbientNPC
from game.entities.collectible import Collectible
from game.entities.distractor import Distractor
from game.entities.secret import HiddenCache
from game.services.asset_manager import AssetManager
from game.world.base_level import BaseLevel


class CorridorLevel(BaseLevel):
    """Два блока первого этажа, соединённые длинным переходом.

    Планировка вдохновлена предоставленной схемой корпуса: аудитории идут
    вдоль коридоров, а основные части здания соединены нижним переходом.
    Все аудитории первого этажа имеют номера формата «Р-1XX».
    """

    WORLD_SIZE = (2048, 1360)
    TILE_SIZE = 48

    FLOOR_A = (160, 174, 181)
    ROOM_COLOR = (224, 231, 234)
    ROOM_BORDER = (91, 103, 111)
    WALL = (53, 65, 81)
    TEXT = (55, 66, 77)
    DOOR = (174, 151, 116)

    def __init__(self) -> None:
        super().__init__(
            title="Корпус ИРИТ-РТФ — 1 этаж",
            time_limit=330.0,
            player_start_position=(950, 1090),
            world_size=self.WORLD_SIZE,
        )

        # Геометрия проходов: два вертикальных блока и соединяющий их холл.
        self.block_a_corridor = pygame.Rect(360, 70, 140, 1010)
        self.block_b_corridor = pygame.Rect(1450, 450, 140, 630)
        self.connector = pygame.Rect(360, 1060, 1230, 140)
        self.cafeteria = pygame.Rect(1160, 80, 720, 370)
        self.central_core = pygame.Rect(810, 70, 310, 980)
        self.entrance_area = pygame.Rect(830, 1200, 280, 118)

        # Аудитории занимают боковые крылья. Они отображаются как помещения,
        # но пока закрыты для входа: игровые взаимодействия расположены в холлах.
        self.classrooms: list[tuple[pygame.Rect, str, str]] = []
        self.obstacles: list[pygame.Rect] = []

        block_a_left = [
            "Р-101", "Р-103", "Р-105", "Р-107", "Р-109", "Р-111", "Р-113",
            "Р-115", "Р-117", "Р-119", "Р-121", "Р-123", "Р-125", "Р-127",
        ]
        block_a_right = [
            "Р-102", "Р-104", "Р-106", "Р-108", "Р-110", "Р-112", "Р-114",
            "Р-116", "Р-118", "Р-120", "Р-122", "Р-124", "Р-126", "Р-128",
        ]

        for index, room_name in enumerate(block_a_left):
            y = 84 + index * 68
            self._add_classroom(pygame.Rect(80, y, 270, 63), room_name, "right")
        for index, room_name in enumerate(block_a_right):
            y = 84 + index * 68
            self._add_classroom(pygame.Rect(510, y, 270, 63), room_name, "left")

        block_b_left = ["Р-146", "Р-144", "Р-142", "Р-140", "Р-138А", "Р-138"]
        block_b_right = ["Р-145", "Р-143", "Р-141", "Р-139", "Р-137", "Р-135"]
        for index, room_name in enumerate(block_b_left):
            y = 510 + index * 88
            self._add_classroom(pygame.Rect(1165, y, 265, 82), room_name, "right")
        for index, room_name in enumerate(block_b_right):
            y = 510 + index * 88
            self._add_classroom(pygame.Rect(1635, y, 245, 82), room_name, "left")

        # Центральная часть между блоками и внешние стены не дают уйти
        # в пустые области карты. Нижний переход остаётся свободным.
        self.central_wall = self.central_core.copy()
        self.outer_walls = [
            pygame.Rect(42, 42, 1964, 24),
            pygame.Rect(42, 70, 24, 1010),
            pygame.Rect(1888, 70, 24, 1010),
            pygame.Rect(780, 70, 30, 980),
            pygame.Rect(1120, 70, 30, 980),
            # Нижняя стена оставляет проход в центральный входной холл.
            pygame.Rect(42, 1200, 788, 24),
            pygame.Rect(1110, 1200, 898, 24),
        ]
        self.obstacles.extend([self.central_wall, *self.outer_walls])

        # Мебель столовой — можно обходить, а сама столовая доступна из блока Б.
        self.cafeteria_counter = pygame.Rect(1260, 125, 500, 48)
        self.cafeteria_tables = [
            pygame.Rect(1240, 235, 110, 58),
            pygame.Rect(1410, 235, 110, 58),
            pygame.Rect(1660, 235, 110, 58),
            pygame.Rect(1760, 345, 78, 48),
        ]
        self.obstacles.extend([self.cafeteria_counter, *self.cafeteria_tables])

        # Дополнительные объекты в главном переходе и около лестничной зоны.
        self.lockers = pygame.Rect(640, 1110, 150, 48)
        self.stairs = pygame.Rect(1515, 1115, 58, 60)
        self.obstacles.extend([self.lockers, self.stairs])

        # Четыре учебных предмета распределены по обоим блокам и столовой.
        self.collectibles = [
            Collectible("schedule", "Расписание", (415, 225), (80, 140, 185), "Р"),
            Collectible("assignment", "Задание", (415, 805), (190, 145, 75), "З"),
            Collectible("lab_notes", "Записи лабораторной", (1520, 790), (95, 155, 115), "Л"),
            Collectible("student_pass", "Студенческий пропуск", (1835, 270), (165, 105, 155), "П"),
        ]

        self.npcs = [
            AmbientNPC(
                "Студенты у столовой", (1280, 395),
                [
                    "Сегодня в столовой снова очередь. Хорошо, что до зачёта ещё есть время!",
                    "Мы после пары обсуждаем лабораторную. Удачи с подготовкой!",
                ],
            ),
            AmbientNPC(
                "Старшекурсники в холле", (1510, 700),
                [
                    "На первом этаже аудитории начинаются с Р-1. Не перепутай корпус!",
                    "Совет: сначала собери материалы, а потом иди на зачёт.",
                ],
            ),
        ]

        self.distractors = [
            Distractor(
                "water_cooler", "Кулер", (415, 520), (90, 155, 175), "В",
                "Зашла попить воды — и разговор у кулера затянулся!",
                radius=88.0, cooldown=7.5,
            ),
            Distractor(
                "cafeteria", "Столовая", (1510, 330), (180, 125, 75), "К",
                "Запах еды отвлекает. Перерыв кажется очень заманчивым!",
                radius=105.0, cooldown=8.0,
            ),
            Distractor(
                "stairs_chat", "Знакомые у лестницы", (1520, 1015), (175, 105, 145), "!",
                "Кто-то знакомый встретился в коридоре. Надо поболтать!",
                radius=90.0, cooldown=7.0,
            ),
            Distractor(
                "notice_board", "Стенд объявлений", (830, 1135), (95, 145, 115), "i",
                "На стенде столько объявлений — можно зависнуть надолго.",
                radius=86.0, cooldown=7.5,
            ),
        ]

        self.secret = HiddenCache(
            position=(1190, 1138),
            reward_seconds=30.0,
            discovery_radius=86.0,
            interaction_radius=44.0,
        )

        self._room_font = pygame.font.SysFont("arial", 15, bold=True)
        self._small_font = pygame.font.SysFont("arial", 19, bold=True)
        self._large_font = pygame.font.SysFont("arial", 26, bold=True)
        self._cafeteria_font = pygame.font.SysFont("arial", 23, bold=True)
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
            base_color=(43, 51, 65),
        )

    def _add_classroom(
        self,
        rect: pygame.Rect,
        room_name: str,
        door_side: str,
    ) -> None:
        """Регистрирует помещение, подпись, дверь и коллизию."""
        self.classrooms.append((rect, room_name, door_side))
        self.obstacles.append(rect.copy())

    def draw(
        self,
        screen: pygame.Surface,
        elapsed_time: float = 0.0,
        player_rect: pygame.Rect | None = None,
    ) -> None:
        """Рисует весь большой этаж в мировых координатах."""
        screen.blit(self._floor_layer, (0, 0))
        self._draw_corridor(screen, self.block_a_corridor)
        self._draw_corridor(screen, self.block_b_corridor)
        self._draw_corridor(screen, self.connector)
        self._draw_entrance(screen)
        pygame.draw.rect(screen, (65, 77, 91), self.central_core)
        pygame.draw.rect(screen, self.WALL, self.central_core, width=8)
        for wall in self.outer_walls:
            pygame.draw.rect(screen, self.WALL, wall)
        self._draw_cafeteria(screen)
        self._draw_classrooms(screen)
        self._draw_building_labels(screen)
        self._draw_lobby_objects(screen)

        for npc in self.npcs:
            npc.draw(screen, elapsed_time, player_rect)

        for distractor in self.distractors:
            distractor.draw(screen, elapsed_time)
        if self.secret is not None and player_rect is not None:
            self.secret.draw(screen, player_rect, elapsed_time)
        for item in self.collectibles:
            item.draw(screen, elapsed_time)

    def _draw_corridor(self, screen: pygame.Surface, rect: pygame.Rect) -> None:
        """Рисует границы прохода поверх заранее собранной текстуры пола."""
        pygame.draw.rect(screen, self.WALL, rect, width=8)

    def _draw_entrance(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, (132, 145, 153), self.entrance_area)
        pygame.draw.rect(screen, self.WALL, self.entrance_area, width=7)
        for step in range(4):
            y = self.entrance_area.y + 52 + step * 12
            pygame.draw.line(
                screen, (205, 211, 210),
                (self.entrance_area.x + 54, y),
                (self.entrance_area.right - 54, y), 3,
            )

    def _draw_cafeteria(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, (185, 196, 194), self.cafeteria, border_radius=8)
        pygame.draw.rect(screen, self.WALL, self.cafeteria, width=9, border_radius=8)
        title = self._cafeteria_font.render("СТОЛОВАЯ", True, self.TEXT)
        screen.blit(title, title.get_rect(center=(self.cafeteria.centerx, 205)))

        # Линия стойки и доступные для обхода столы.
        pygame.draw.rect(screen, (108, 91, 77), self.cafeteria_counter, border_radius=5)
        AssetManager.blit_stretched(
            screen, "environment/furniture/wood_surface.png", self.cafeteria_counter.inflate(-4, -4)
        )
        pygame.draw.rect(screen, (76, 65, 58), self.cafeteria_counter, width=3, border_radius=5)
        for table in self.cafeteria_tables:
            pygame.draw.rect(screen, (119, 94, 72), table, border_radius=7)
            AssetManager.blit_stretched(
                screen, "environment/furniture/wood_surface.png", table.inflate(-5, -5)
            )
            pygame.draw.rect(screen, (71, 61, 55), table, width=3, border_radius=7)
            pygame.draw.circle(screen, (225, 214, 190), table.center, 5)

        # Открытый проход в блок Б подчёркнут светлой полосой пола.
        doorway = pygame.Rect(1460, self.cafeteria.bottom - 5, 120, 14)
        pygame.draw.rect(screen, self.FLOOR_A, doorway)

    def _draw_classrooms(self, screen: pygame.Surface) -> None:
        for rect, room_name, door_side in self.classrooms:
            pygame.draw.rect(screen, self.ROOM_COLOR, rect)
            pygame.draw.rect(screen, self.ROOM_BORDER, rect, width=3)

            label = self._room_font.render(room_name, True, self.TEXT)
            screen.blit(label, label.get_rect(center=rect.center))

            # Небольшой цветной сегмент обозначает дверь со стороны коридора.
            door_y = rect.centery - 11
            door_x = rect.right - 4 if door_side == "right" else rect.left - 2
            pygame.draw.rect(screen, self.DOOR, (door_x, door_y, 7, 22))

    def _draw_building_labels(self, screen: pygame.Surface) -> None:
        label_a = self._large_font.render("БЛОК А · 1 ЭТАЖ", True, (230, 235, 242))
        label_b = self._large_font.render("БЛОК Б · 1 ЭТАЖ", True, (230, 235, 242))
        screen.blit(label_a, label_a.get_rect(center=(430, 42)))
        screen.blit(label_b, label_b.get_rect(center=(1520, 420)))

        core_label = self._small_font.render("ТЕХНИЧЕСКАЯ ЗОНА", True, (180, 190, 205))
        screen.blit(core_label, core_label.get_rect(center=self.central_core.center))

    def _draw_lobby_objects(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, (101, 111, 121), self.lockers, border_radius=5)
        pygame.draw.rect(screen, (58, 68, 79), self.lockers, width=3, border_radius=5)
        for x in range(self.lockers.x + 18, self.lockers.right, 32):
            pygame.draw.line(
                screen, (185, 195, 203), (x, self.lockers.y + 5), (x, self.lockers.bottom - 5), 2
            )

        pygame.draw.rect(screen, (139, 128, 116), self.stairs, border_radius=4)
        pygame.draw.rect(screen, (63, 70, 79), self.stairs, width=3, border_radius=4)
        for y in range(self.stairs.y + 12, self.stairs.bottom, 14):
            pygame.draw.line(
                screen, (225, 218, 204),
                (self.stairs.x + 7, y), (self.stairs.right - 7, y), 2,
            )

        entrance = self._small_font.render("ВХОД В КОРПУС", True, (235, 238, 242))
        screen.blit(entrance, entrance.get_rect(center=(970, 1227)))
