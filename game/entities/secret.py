"""Скрытый необязательный тайник на уровне."""

import pygame


class HiddenCache:
    """Тайник, который можно обнаружить рядом и открыть клавишей действия."""

    def __init__(
        self,
        position: tuple[int, int],
        reward_seconds: float = 20.0,
        discovery_radius: float = 76.0,
        interaction_radius: float = 42.0,
    ) -> None:
        if reward_seconds < 0:
            raise ValueError("Награда тайника не может быть отрицательной")

        self.rect = pygame.Rect(position[0], position[1], 24, 24)
        self.reward_seconds = float(reward_seconds)
        self.discovery_radius = discovery_radius
        self.interaction_radius = interaction_radius
        self._is_found = False
        self._font = pygame.font.SysFont("arial", 16, bold=True)

    @property
    def is_found(self) -> bool:
        return self._is_found

    def is_visible_to(self, player_rect: pygame.Rect) -> bool:
        """Тайник подаёт визуальную подсказку, только когда игрок рядом."""
        return (
            not self._is_found
            and self._distance_to(player_rect) <= self.discovery_radius
        )

    def is_near(self, player_rect: pygame.Rect) -> bool:
        """Проверяет, можно ли открыть тайник из текущей позиции."""
        return (
            not self._is_found
            and self._distance_to(player_rect) <= self.interaction_radius
        )

    def reveal(self) -> bool:
        """Открывает тайник. Повторное открытие ничего не делает."""
        if self._is_found:
            return False
        self._is_found = True
        return True

    def draw(self, surface: pygame.Surface, player_rect: pygame.Rect) -> None:
        if not self.is_visible_to(player_rect):
            return

        center = self.rect.center
        pygame.draw.circle(surface, (224, 190, 105), center, 15, width=2)
        pygame.draw.circle(surface, (245, 225, 175), center, 4)
        label = self._font.render("?", True, (255, 240, 195))
        surface.blit(label, label.get_rect(center=(center[0], center[1] - 22)))

    def _distance_to(self, player_rect: pygame.Rect) -> float:
        return pygame.Vector2(self.rect.center).distance_to(player_rect.center)
