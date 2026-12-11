"""Общий интерфейс и повторно используемая логика игровых локаций."""

from abc import ABC, abstractmethod

import pygame

from game.entities.ambient_npc import AmbientNPC
from game.entities.collectible import Collectible
from game.entities.distractor import Distractor
from game.entities.secret import HiddenCache
from game.settings import WINDOW_SIZE


class BaseLevel(ABC):
    """Базовая модель уровня.

    Конкретные уровни отвечают за собственную геометрию и оформление,
    а общие игровые объекты и поиск взаимодействий устроены одинаково.
    """

    def __init__(
        self,
        title: str,
        time_limit: float,
        player_start_position: tuple[int, int],
        world_size: tuple[int, int] = WINDOW_SIZE,
    ) -> None:
        if time_limit <= 0:
            raise ValueError("Лимит времени уровня должен быть положительным")

        self.title = title
        self.time_limit = float(time_limit)
        self.player_start_position = player_start_position
        self.world_size = world_size

        # У маленькой стартовой локации сохраняется прежняя геометрия.
        # Большие карты получают границы, соответствующие размеру всего мира.
        if world_size == WINDOW_SIZE:
            self.room_rect = pygame.Rect(36, 68, 888, 430)
        else:
            self.room_rect = pygame.Rect(36, 36, world_size[0] - 72, world_size[1] - 72)
        self.bounds = self.room_rect.inflate(-12, -12)

        self.obstacles: list[pygame.Rect] = []
        self.collectibles: list[Collectible] = []
        self.distractors: list[Distractor] = []
        self.npcs: list[AmbientNPC] = []
        self.secret: HiddenCache | None = None

    def find_nearby_collectible(
        self,
        player_rect: pygame.Rect,
    ) -> Collectible | None:
        """Находит ближайший ещё не собранный предмет рядом с героиней."""
        nearby = [item for item in self.collectibles if item.is_near(player_rect)]
        if not nearby:
            return None
        return min(
            nearby,
            key=lambda item: pygame.Vector2(item.rect.center).distance_to(
                player_rect.center
            ),
        )

    def find_nearby_npc(self, player_rect: pygame.Rect) -> AmbientNPC | None:
        """Возвращает ближайшую группу студентов в зоне разговора."""
        nearby = [npc for npc in self.npcs if npc.is_near(player_rect)]
        if not nearby:
            return None
        return min(
            nearby,
            key=lambda npc: pygame.Vector2(npc.rect.center).distance_to(player_rect.center),
        )

    def find_nearby_secret(self, player_rect: pygame.Rect) -> HiddenCache | None:
        """Возвращает тайник, если он существует и доступен для взаимодействия."""
        if self.secret is not None and self.secret.is_near(player_rect):
            return self.secret
        return None

    @abstractmethod
    def draw(
        self,
        screen: pygame.Surface,
        elapsed_time: float = 0.0,
        player_rect: pygame.Rect | None = None,
    ) -> None:
        """Отрисовывает конкретную локацию и её игровые объекты."""
        raise NotImplementedError
