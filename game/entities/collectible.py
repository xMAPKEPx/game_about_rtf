"""Подбираемые учебные материалы с лёгкой анимацией."""

import math
import pygame

from game.services.asset_manager import AssetManager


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
        self._sprite_path = f"collectibles/{item_id}.png"
        try:
            self._sprite = AssetManager.load_image(self._sprite_path)
        except (FileNotFoundError, pygame.error):
            self._sprite = None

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
        center = (self.rect.centerx, self.rect.centery + bob)
        pygame.draw.ellipse(surface, (55, 49, 45),
                            pygame.Rect(center[0] - 14, self.rect.bottom - 2, 28, 8))
        pygame.draw.circle(surface, (*self.color, 45), center, 25 + pulse, width=2)

        if self._sprite is not None:
            destination = pygame.Rect(center[0] - 23, center[1] - 26, 46, 50)
            AssetManager.blit_contained(surface, self._sprite_path, destination)
        else:
            floating = self.rect.move(0, bob)
            pygame.draw.rect(surface, (48, 44, 49), floating.move(0, 2), border_radius=7)
            pygame.draw.rect(surface, self.color, floating, border_radius=7)
            pygame.draw.rect(surface, (255, 246, 220), floating, width=2, border_radius=7)
            label = self._font.render(self.symbol, True, (255, 255, 255))
            surface.blit(label, label.get_rect(center=center))
