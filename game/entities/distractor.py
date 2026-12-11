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
        """Рисует сам объект; радиус срабатывания остаётся невидимым."""
        center = self.rect.center
        if self.is_ready:
            pulse = 2 + int((math.sin(elapsed_time * 3.0) + 1) * 2)
            # Компактный акцент вокруг маркера вместо визуализации хитбокса.
            pygame.draw.circle(
                surface,
                self.color,
                center,
                self.rect.width // 2 + pulse + 4,
                width=2,
            )

        ready_factor = 1.0 if self.is_ready else 0.48
        tint = tuple(int(channel * ready_factor) for channel in self.color)
        pygame.draw.ellipse(surface, (42, 39, 43), self.rect.inflate(8, 8).move(2, 5))
        pygame.draw.rect(surface, (48, 43, 49), self.rect.inflate(4, 4), border_radius=12)
        pygame.draw.rect(surface, tint, self.rect, border_radius=10)
        pygame.draw.rect(surface, (250, 244, 228), self.rect, width=2, border_radius=10)
        pygame.draw.line(surface, (255, 255, 255),
                         (self.rect.left + 9, self.rect.top + 5),
                         (self.rect.right - 9, self.rect.top + 5), 2)
        label = self._font.render(self.symbol, True, (255, 255, 255))
        surface.blit(label, label.get_rect(center=center))
        if not self.is_ready:
            ratio = self._cooldown_left / self.cooldown_duration
            pygame.draw.arc(surface, (255, 235, 190), self.rect.inflate(9, 9),
                            -math.pi / 2, -math.pi / 2 + math.tau * (1 - ratio), 3)
