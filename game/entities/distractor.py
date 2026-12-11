"""Объекты, которые отвлекают героиню от подготовки."""

import math

import pygame

from game.services.asset_manager import AssetManager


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
        self._sprite_path = self._asset_for_id(distractor_id)
        self._sprite_size = self._size_for_id(distractor_id)
        try:
            self._sprite = AssetManager.load_scaled(self._sprite_path, self._sprite_size)
        except (FileNotFoundError, pygame.error):
            self._sprite = None

    @staticmethod
    def _asset_for_id(distractor_id: str) -> str:
        assets = {
            "music_speaker": "distractors/speaker.png",
            "friends": "distractors/friends.png",
            "phone": "distractors/phone.png",
            "water_cooler": "distractors/water_cooler.png",
            "cafeteria": "distractors/cafeteria.png",
            "stairs_chat": "distractors/stairs_chat.png",
            "notice_board": "distractors/notice_board.png",
            "lab_group": "distractors/lab_group.png",
            "coffee_machine": "distractors/coffee_machine.png",
            "printer": "distractors/printer.png",
            "chat": "distractors/chat.png",
            "phone_notification": "distractors/phone_notification.png",
        }
        return assets.get(distractor_id, "distractors/speaker.png")

    @staticmethod
    def _size_for_id(distractor_id: str) -> tuple[int, int]:
        sizes = {
            "music_speaker": (58, 58), "friends": (76, 58), "phone": (44, 58),
            "water_cooler": (42, 58), "cafeteria": (58, 50),
            "stairs_chat": (76, 58), "notice_board": (58, 58),
            "lab_group": (76, 58), "coffee_machine": (44, 58),
            "printer": (58, 52), "chat": (76, 58), "phone_notification": (44, 58),
        }
        return sizes.get(distractor_id, (54, 54))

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
        """Отрисовывает тематическую PNG-текстуру, не показывая радиус действия."""
        center = self.rect.center
        pygame.draw.ellipse(
            surface, (42, 39, 43),
            pygame.Rect(center[0] - 19, center[1] + 17, 38, 10),
        )

        if self._sprite is not None:
            opacity = 255 if self.is_ready else 170
            sprite = self._sprite if opacity == 255 else self._sprite.copy()
            if opacity < 255:
                sprite.set_alpha(opacity)
            bob = round(math.sin(elapsed_time * 2.2 + self.rect.x * 0.01) * 1.5)
            destination = sprite.get_rect(center=(center[0], center[1] - 2 + bob))
            surface.blit(sprite, destination)
        else:
            # Совместимый fallback для неизвестных/отсутствующих текстур.
            ready_factor = 1.0 if self.is_ready else 0.48
            tint = tuple(int(channel * ready_factor) for channel in self.color)
            pygame.draw.ellipse(surface, (42, 39, 43), self.rect.inflate(8, 8).move(2, 5))
            pygame.draw.rect(surface, (48, 43, 49), self.rect.inflate(4, 4), border_radius=12)
            pygame.draw.rect(surface, tint, self.rect, border_radius=10)
            pygame.draw.rect(surface, (250, 244, 228), self.rect, width=2, border_radius=10)
            label = self._font.render(self.symbol, True, (255, 255, 255))
            surface.blit(label, label.get_rect(center=center))

