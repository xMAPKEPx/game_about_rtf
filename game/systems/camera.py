"""Камера, которая удерживает героиню в поле зрения на больших картах."""

import pygame


class Camera:
    """Вычисляет видимую область игрового мира.

    Камера старается держать цель в центре окна, но останавливается у краёв
    карты, чтобы за границами мира не появлялись пустые полосы.
    """

    def __init__(
        self,
        world_size: tuple[int, int],
        viewport_size: tuple[int, int],
    ) -> None:
        if world_size[0] <= 0 or world_size[1] <= 0:
            raise ValueError("Размер игрового мира должен быть положительным")
        if viewport_size[0] <= 0 or viewport_size[1] <= 0:
            raise ValueError("Размер окна камеры должен быть положительным")

        self.world_width, self.world_height = world_size
        self.viewport_width, self.viewport_height = viewport_size
        self.x = 0
        self.y = 0
        self._viewport_rect = pygame.Rect(0, 0, *viewport_size)

    @property
    def viewport_rect(self) -> pygame.Rect:
        """Прямоугольник мира, который нужно показать в окне."""
        self._viewport_rect.topleft = (self.x, self.y)
        return self._viewport_rect

    def update(self, target_rect: pygame.Rect) -> None:
        """Перемещает камеру вслед за целью с ограничением по краям мира."""
        max_x = max(0, self.world_width - self.viewport_width)
        max_y = max(0, self.world_height - self.viewport_height)

        desired_x = target_rect.centerx - self.viewport_width // 2
        desired_y = target_rect.centery - self.viewport_height // 2

        self.x = max(0, min(max_x, desired_x))
        self.y = max(0, min(max_y, desired_y))
