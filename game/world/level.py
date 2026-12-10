"""Игровая комната общежития."""

import pygame

from game.entities.collectible import Collectible
from game.entities.distractor import Distractor

from game.settings import (
    BED_COLOR,
    DESK_COLOR,
    FLOOR_COLOR_A,
    FLOOR_COLOR_B,
    FURNITURE_BORDER_COLOR,
    ROOM_BACKGROUND_COLOR,
    WALL_COLOR,
)


class Level:
    """Хранит границы комнаты, мебель и отрисовывает окружение."""

    TILE_SIZE = 48

    def __init__(self) -> None:
        self.room_rect = pygame.Rect(36, 68, 888, 430)
        # Внутренняя область комнаты: герой не может заходить на толщину стен.
        self.bounds = self.room_rect.inflate(-12, -12)

        # Прямоугольники мебели одновременно используются как препятствия.
        self.bed = pygame.Rect(86, 108, 220, 132)
        self.desk = pygame.Rect(640, 108, 210, 112)
        self.wardrobe = pygame.Rect(82, 354, 150, 105)
        self.bookshelf = pygame.Rect(722, 350, 155, 108)

        self.obstacles = [
            self.bed,
            self.desk,
            self.wardrobe,
            self.bookshelf,
        ]

        # Учебные материалы лежат в свободных местах комнаты.
        self.collectibles = [
            Collectible("lecture_notes", "Конспект лекций", (390, 125), (75, 135, 190), "К"),
            Collectible("seminar_notes", "Записи семинаров", (520, 390), (85, 155, 110), "С"),
            Collectible("methodical", "Методичка", (350, 425), (190, 145, 75), "М"),
            Collectible("cheat_sheet", "Шпаргалка", (545, 265), (170, 105, 145), "Ш"),
        ]

        # Отвлекающие факторы. Их зоны не перекрывают мебель.
        self.distractors = [
            Distractor(
                "music_speaker",
                "Музыка",
                (405, 285),
                (105, 115, 195),
                "♪",
                "Классный трек! Хочется заслушаться...",
                radius=82.0,
            ),
            Distractor(
                "friends",
                "Друзья",
                (485, 155),
                (190, 125, 85),
                "!",
                "Друзья зовут поболтать. Сложно отказаться!",
                radius=78.0,
            ),
            Distractor(
                "phone",
                "Телефон",
                (570, 355),
                (85, 155, 145),
                "☎",
                "Новое уведомление! Опять кто-то написал.",
                radius=76.0,
            ),
        ]

    def draw(self, screen: pygame.Surface, elapsed_time: float = 0.0) -> None:
        """Рисует комнату, мебель, отвлечения и учебные материалы."""
        screen.fill(ROOM_BACKGROUND_COLOR)
        self._draw_floor(screen)
        pygame.draw.rect(screen, WALL_COLOR, self.room_rect, width=12, border_radius=5)

        self._draw_bed(screen)
        self._draw_desk(screen)
        self._draw_wardrobe(screen)
        self._draw_bookshelf(screen)
        for distractor in self.distractors:
            distractor.draw(screen, elapsed_time)
        for item in self.collectibles:
            item.draw(screen)

    def find_nearby_collectible(self, player_rect: pygame.Rect) -> Collectible | None:
        """Возвращает ближайший доступный предмет в радиусе взаимодействия."""
        nearby = [item for item in self.collectibles if item.is_near(player_rect)]
        if not nearby:
            return None
        return min(
            nearby,
            key=lambda item: pygame.Vector2(item.rect.center).distance_to(player_rect.center),
        )

    def _draw_floor(self, screen: pygame.Surface) -> None:
        """Рисует простой клетчатый пол."""
        for row, y in enumerate(range(self.bounds.top, self.bounds.bottom, self.TILE_SIZE)):
            for column, x in enumerate(range(self.bounds.left, self.bounds.right, self.TILE_SIZE)):
                color = FLOOR_COLOR_A if (row + column) % 2 == 0 else FLOOR_COLOR_B
                tile = pygame.Rect(x, y, self.TILE_SIZE, self.TILE_SIZE)
                tile = tile.clip(self.bounds)
                pygame.draw.rect(screen, color, tile)

    def _draw_bed(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, FURNITURE_BORDER_COLOR, self.bed, border_radius=9)
        inner = self.bed.inflate(-10, -10)
        pygame.draw.rect(screen, BED_COLOR, inner, border_radius=7)
        pillow = pygame.Rect(inner.x + 12, inner.y + 10, 62, 28)
        pygame.draw.rect(screen, (230, 222, 207), pillow, border_radius=6)
        blanket = pygame.Rect(inner.x + 12, inner.y + 49, inner.width - 24, inner.height - 60)
        pygame.draw.rect(screen, (145, 118, 174), blanket, border_radius=5)

    def _draw_desk(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, FURNITURE_BORDER_COLOR, self.desk, border_radius=7)
        tabletop = self.desk.inflate(-8, -8)
        pygame.draw.rect(screen, DESK_COLOR, tabletop, border_radius=5)

        # Ноутбук на столе.
        laptop = pygame.Rect(self.desk.centerx - 42, self.desk.centery - 31, 84, 55)
        pygame.draw.rect(screen, (55, 62, 78), laptop, border_radius=5)
        pygame.draw.rect(screen, (115, 175, 200), laptop.inflate(-8, -8), border_radius=3)
        pygame.draw.line(
            screen,
            (205, 205, 205),
            (laptop.left - 5, laptop.bottom + 5),
            (laptop.right + 5, laptop.bottom + 5),
            4,
        )

    def _draw_wardrobe(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, FURNITURE_BORDER_COLOR, self.wardrobe, border_radius=5)
        inner = self.wardrobe.inflate(-7, -7)
        pygame.draw.rect(screen, (145, 105, 75), inner, border_radius=4)
        pygame.draw.line(screen, FURNITURE_BORDER_COLOR, inner.center, (inner.centerx, inner.bottom), 3)
        pygame.draw.circle(screen, (225, 195, 125), (inner.centerx - 8, inner.centery), 3)
        pygame.draw.circle(screen, (225, 195, 125), (inner.centerx + 8, inner.centery), 3)

    def _draw_bookshelf(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, FURNITURE_BORDER_COLOR, self.bookshelf, border_radius=5)
        inner = self.bookshelf.inflate(-8, -8)
        pygame.draw.rect(screen, (126, 87, 59), inner, border_radius=3)
        shelf_y = inner.centery
        pygame.draw.line(screen, FURNITURE_BORDER_COLOR, (inner.left, shelf_y), (inner.right, shelf_y), 5)

        book_colors = [
            (190, 89, 84),
            (80, 130, 170),
            (205, 175, 95),
            (92, 145, 105),
            (150, 115, 165),
        ]
        for index, color in enumerate(book_colors):
            book_x = inner.x + 9 + index * 25
            top_book = pygame.Rect(book_x, inner.y + 9, 18, 37)
            bottom_book = pygame.Rect(book_x, shelf_y + 7, 18, 37)
            pygame.draw.rect(screen, color, top_book, border_radius=2)
            pygame.draw.rect(screen, color, bottom_book, border_radius=2)
