"""Объекты, которые отвлекают героиню от подготовки."""

import math

import pygame


class Distractor:
    """Зона отвлечения с длительностью эффекта и временем перезарядки.

    Объект не управляет игроком напрямую: он сообщает, можно ли активировать
    отвлечение, и хранит собственный таймер перезарядки.
    """

    def __init__(
        self,
        distractor_id: str,
        title: str,
        position: tuple[int, int],
        color: tuple[int, int, int],
        symbol: str,
        message: str,
        radius: float = 76.0,
        cooldown: float = 9.0,
    ) -> None:
        self.distractor_id = distractor_id
        self.title = title
        self.rect = pygame.Rect(position[0], position[1], 42, 42)
        self.color = color
        self.symbol = symbol
        self.message = message
        self.radius = radius
        self.cooldown_duration = cooldown
        self._cooldown_left = 0.0
        self._font = pygame.font.SysFont("arial", 19, bold=True)

    @property
    def is_ready(self) -> bool:
        """Можно ли снова активировать этот отвлекающий фактор."""
        return self._cooldown_left <= 0.0

    def update(self, dt: float) -> None:
        """Уменьшает время перезарядки."""
        self._cooldown_left = max(0.0, self._cooldown_left - dt)

    def is_near(self, player_rect: pygame.Rect) -> bool:
        """Проверяет, находится ли игрок в зоне действия объекта."""
        distance = pygame.Vector2(self.rect.center).distance_to(player_rect.center)
        return distance <= self.radius

    def activate(self) -> None:
        """Запускает перезарядку после срабатывания."""
        self._cooldown_left = self.cooldown_duration

    def draw(self, surface: pygame.Surface, elapsed_time: float = 0.0) -> None:
        """Рисует объект и ненавязчивую пульсирующую зону действия."""
        if self.is_ready:
            pulse = 3 + int((math.sin(elapsed_time * 3.0) + 1) * 2)
            pygame.draw.circle(
                surface,
                (*self.color, 45),
                self.rect.center,
                int(self.radius),
                width=1,
            )
            pygame.draw.circle(
                surface,
                self.color,
                self.rect.center,
                self.rect.width // 2 + pulse,
                width=2,
            )

        pygame.draw.rect(surface, (55, 48, 48), self.rect.move(2, 4), border_radius=8)
        pygame.draw.rect(surface, self.color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (245, 239, 225), self.rect, width=2, border_radius=8)
        label = self._font.render(self.symbol, True, (255, 255, 255))
        surface.blit(label, label.get_rect(center=self.rect.center))
