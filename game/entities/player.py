"""Игровой персонаж и его перемещение."""

import pygame

from game.settings import (
    PLAYER_HAIR_COLOR,
    PLAYER_SHIRT_COLOR,
    PLAYER_SIZE,
    PLAYER_SKIN_COLOR,
    PLAYER_SPEED,
    TEXT_COLOR,
)


class Player:
    """Управляемая героиня.

    Пока вместо внешнего спрайта используется простая отрисовка фигуры.
    Позже её можно будет заменить изображением, не меняя логику уровня.
    """

    def __init__(
        self,
        position: tuple[int, int],
        speed: float = PLAYER_SPEED,
    ) -> None:
        self.speed = speed
        self.position = pygame.Vector2(position)
        self.rect = pygame.Rect(*position, *PLAYER_SIZE)

    def update(
        self,
        dt: float,
        bounds: pygame.Rect,
        obstacles: list[pygame.Rect],
        speed_multiplier: float = 1.0,
    ) -> None:
        """Перемещает героиню с учётом стен и мебели."""
        keys = pygame.key.get_pressed()

        direction = pygame.Vector2(
            int(keys[pygame.K_d] or keys[pygame.K_RIGHT])
            - int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
            int(keys[pygame.K_s] or keys[pygame.K_DOWN])
            - int(keys[pygame.K_w] or keys[pygame.K_UP]),
        )

        if direction.length_squared() == 0:
            return

        # Нормализация не позволяет двигаться по диагонали быстрее.
        direction.normalize_ip()
        movement = direction * self.speed * speed_multiplier * dt

        # Раздельное перемещение по осям позволяет скользить вдоль мебели.
        self._move_axis(movement.x, horizontal=True, bounds=bounds, obstacles=obstacles)
        self._move_axis(movement.y, horizontal=False, bounds=bounds, obstacles=obstacles)

    def _move_axis(
        self,
        amount: float,
        *,
        horizontal: bool,
        bounds: pygame.Rect,
        obstacles: list[pygame.Rect],
    ) -> None:
        """Перемещает персонажа по одной оси и отменяет движение при столкновении."""
        if amount == 0:
            return

        axis = "x" if horizontal else "y"
        old_value = getattr(self.position, axis)
        setattr(self.position, axis, old_value + amount)
        self._sync_rect()

        # Не выпускаем персонажа за пределы комнаты.
        self.rect.clamp_ip(bounds)
        setattr(self.position, axis, float(getattr(self.rect, axis)))

        if any(self.rect.colliderect(obstacle) for obstacle in obstacles):
            setattr(self.position, axis, old_value)
            self._sync_rect()

    def _sync_rect(self) -> None:
        """Синхронизирует целочисленный прямоугольник с точной позицией."""
        self.rect.x = round(self.position.x)
        self.rect.y = round(self.position.y)

    def draw(self, surface: pygame.Surface) -> None:
        """Рисует временный спрайт героини."""
        x, y = self.rect.topleft
        width, height = self.rect.size

        # Тень.
        shadow = pygame.Rect(x + 2, y + height - 7, width - 4, 9)
        pygame.draw.ellipse(surface, (90, 78, 70), shadow)

        # Тело, голова и волосы.
        body = pygame.Rect(x + 4, y + 17, width - 8, height - 18)
        pygame.draw.rect(surface, PLAYER_SHIRT_COLOR, body, border_radius=7)
        pygame.draw.rect(surface, TEXT_COLOR, body, width=1, border_radius=7)

        head_center = (x + width // 2, y + 13)
        pygame.draw.circle(surface, PLAYER_SKIN_COLOR, head_center, 10)
        pygame.draw.arc(
            surface,
            PLAYER_HAIR_COLOR,
            pygame.Rect(x + 5, y + 2, width - 10, 23),
            3.14,
            6.28,
            6,
        )
