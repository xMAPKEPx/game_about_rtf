"""Подбираемые учебные материалы."""

import pygame


class Collectible:
    """Один предмет, который героиня может подобрать."""

    def __init__(
        self,
        item_id: str,
        title: str,
        position: tuple[int, int],
        color: tuple[int, int, int],
        symbol: str,
    ) -> None:
        self.item_id = item_id
        self.title = title
        self.rect = pygame.Rect(position[0], position[1], 30, 30)
        self.color = color
        self.symbol = symbol
        self._collected = False
        self._font = pygame.font.SysFont("arial", 18, bold=True)

    @property
    def is_collected(self) -> bool:
        return self._collected

    def mark_collected(self) -> None:
        self._collected = True

    def is_near(self, player_rect: pygame.Rect, radius: float = 58.0) -> bool:
        """Проверяет расстояние между центрами игрока и предмета."""
        distance = pygame.Vector2(self.rect.center).distance_to(player_rect.center)
        return not self._collected and distance <= radius

    def draw(self, surface: pygame.Surface) -> None:
        if self._collected:
            return

        pygame.draw.ellipse(surface, (70, 60, 48), self.rect.move(2, 4))
        pygame.draw.rect(surface, self.color, self.rect, border_radius=6)
        pygame.draw.rect(surface, (248, 239, 215), self.rect, width=2, border_radius=6)
        label = self._font.render(self.symbol, True, (255, 255, 255))
        surface.blit(label, label.get_rect(center=self.rect.center))
