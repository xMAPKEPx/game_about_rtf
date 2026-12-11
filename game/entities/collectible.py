"""Подбираемые учебные материалы с лёгкой анимацией."""

import math
import pygame


class Collectible:
    """Предмет для подбора; анимация не влияет на его область взаимодействия."""

    def __init__(self, item_id: str, title: str, position: tuple[int, int],
                 color: tuple[int, int, int], symbol: str) -> None:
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
        distance = pygame.Vector2(self.rect.center).distance_to(player_rect.center)
        return not self._collected and distance <= radius

    def draw(self, surface: pygame.Surface, elapsed_time: float = 0.0) -> None:
        if self._collected:
            return
        bob = round(math.sin(elapsed_time * 3.2 + self.rect.x * 0.01) * 3)
        pulse = 2 + round((math.sin(elapsed_time * 2.5 + self.rect.y * 0.01) + 1) * 1.5)
        floating = self.rect.move(0, bob)
        center = floating.center
        pygame.draw.ellipse(surface, (55, 49, 45), self.rect.move(3, 5))
        pygame.draw.circle(surface, (*self.color, 45), center, 22 + pulse, width=2)
        pygame.draw.rect(surface, (48, 44, 49), floating.move(0, 2), border_radius=7)
        pygame.draw.rect(surface, self.color, floating, border_radius=7)
        pygame.draw.rect(surface, (255, 246, 220), floating, width=2, border_radius=7)
        pygame.draw.line(surface, (255, 255, 255), (floating.left + 6, floating.top + 5),
                         (floating.right - 6, floating.top + 5), 2)
        label = self._font.render(self.symbol, True, (255, 255, 255))
        surface.blit(label, label.get_rect(center=center))
