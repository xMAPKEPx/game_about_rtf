"""Управляемая героиня с растровыми спрайтами и анимацией ходьбы."""

import math
import pygame

from game.services.asset_manager import AssetManager
from game.settings import (
    PLAYER_HAIR_COLOR, PLAYER_SHIRT_COLOR, PLAYER_SIZE,
    PLAYER_SKIN_COLOR, PLAYER_SPEED,
)


class Player:
    """Героиня. Рендеринг отделён от логики перемещения и столкновений."""

    def __init__(self, position: tuple[int, int], speed: float = PLAYER_SPEED) -> None:
        self.speed = speed
        self.position = pygame.Vector2(position)
        self.rect = pygame.Rect(*position, *PLAYER_SIZE)
        self.facing = "down"
        self._moving = False
        self._animation_time = 0.0
        self._sprite_frames: dict[str, list[pygame.Surface]] = {}
        self._load_sprite_frames()

    def update(self, dt: float, bounds: pygame.Rect, obstacles: list[pygame.Rect],
               speed_multiplier: float = 1.0) -> None:
        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(
            int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
            int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP]),
        )
        self._moving = direction.length_squared() > 0
        if not self._moving:
            return
        if abs(direction.x) > abs(direction.y):
            self.facing = "right" if direction.x > 0 else "left"
        else:
            self.facing = "down" if direction.y > 0 else "up"
        direction.normalize_ip()
        self._animation_time += dt * (10.0 if speed_multiplier >= 0.9 else 6.0)
        movement = direction * self.speed * speed_multiplier * dt
        self._move_axis(movement.x, horizontal=True, bounds=bounds, obstacles=obstacles)
        self._move_axis(movement.y, horizontal=False, bounds=bounds, obstacles=obstacles)

    def _move_axis(self, amount: float, *, horizontal: bool, bounds: pygame.Rect,
                   obstacles: list[pygame.Rect]) -> None:
        if amount == 0:
            return
        axis = "x" if horizontal else "y"
        old_value = getattr(self.position, axis)
        setattr(self.position, axis, old_value + amount)
        self._sync_rect()
        self.rect.clamp_ip(bounds)
        setattr(self.position, axis, float(getattr(self.rect, axis)))
        if any(self.rect.colliderect(obstacle) for obstacle in obstacles):
            setattr(self.position, axis, old_value)
            self._sync_rect()

    def _sync_rect(self) -> None:
        self.rect.x = round(self.position.x)
        self.rect.y = round(self.position.y)

    def _load_sprite_frames(self) -> None:
        """Предзагружает 16 кадров героини: 4 направления по 4 фазы шага."""
        for direction in ("down", "up", "left", "right"):
            frames: list[pygame.Surface] = []
            try:
                for frame in range(4):
                    frames.append(AssetManager.load_scaled(
                        f"player/{direction}_{frame}.png", (56, 64)
                    ))
            except (FileNotFoundError, pygame.error):
                # При неполном наборе ресурсов используется прежний процедурный спрайт.
                self._sprite_frames.clear()
                return
            self._sprite_frames[direction] = frames

    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовывает малинововолосую студентку, не меняя физический Rect."""
        frames = self._sprite_frames.get(self.facing)
        if frames:
            frame_index = int(self._animation_time * 0.4) % len(frames) if self._moving else 0
            sprite = frames[frame_index]
            bob = round(abs(math.sin(self._animation_time)) * 1.0) if self._moving else 0
            # Нижняя точка изображения привязана к физическому Rect; хитбокс остаётся 30×42.
            destination = sprite.get_rect(
                midbottom=(self.rect.centerx, self.rect.bottom + 2 - bob)
            )
            shadow = pygame.Rect(
                self.rect.centerx - 12, self.rect.bottom - 3, 24, 7
            )
            pygame.draw.ellipse(surface, (45, 39, 49), shadow)
            surface.blit(sprite, destination)
            return

        self._draw_procedural_fallback(surface)

    def _draw_procedural_fallback(self, surface: pygame.Surface) -> None:
        """Старый спрайт оставлен как страховка при отсутствии PNG-ресурсов."""
        x, y = self.rect.topleft
        w, h = self.rect.size
        step = math.sin(self._animation_time) if self._moving else 0.0
        bob = round(abs(step) * 1.5) if self._moving else 0
        pygame.draw.ellipse(surface, (55, 48, 48), (x + 2, y + h - 7, w - 4, 10))
        leg_shift = round(step * 3) if self._moving else 0
        pygame.draw.line(surface, (54, 59, 76), (x + 11, y + 31 - bob), (x + 10 - leg_shift, y + h - 3), 5)
        pygame.draw.line(surface, (54, 59, 76), (x + 20, y + 31 - bob), (x + 21 + leg_shift, y + h - 3), 5)
        pygame.draw.ellipse(surface, (42, 43, 54), (x + 4 - leg_shift, y + h - 6, 12, 6))
        pygame.draw.ellipse(surface, (42, 43, 54), (x + 16 + leg_shift, y + h - 6, 12, 6))
        pack_x = x + (1 if self.facing == "left" else 22 if self.facing == "right" else 4)
        pygame.draw.rect(surface, (112, 78, 123), (pack_x, y + 18 - bob, 7, 15), border_radius=3)
        arm_shift = round(step * 2) if self._moving else 0
        pygame.draw.line(surface, PLAYER_SKIN_COLOR, (x + 6, y + 21 - bob), (x + 3 - arm_shift, y + 31 - bob), 4)
        pygame.draw.line(surface, PLAYER_SKIN_COLOR, (x + 24, y + 21 - bob), (x + 27 + arm_shift, y + 31 - bob), 4)
        body = pygame.Rect(x + 5, y + 16 - bob, w - 10, 19)
        pygame.draw.rect(surface, (48, 75, 112), body.move(0, 2), border_radius=6)
        pygame.draw.rect(surface, PLAYER_SHIRT_COLOR, body, border_radius=6)
        pygame.draw.line(surface, (155, 195, 230), (body.left + 4, body.top + 5), (body.right - 4, body.top + 5), 2)
        head = (x + w // 2, y + 12 - bob)
        pygame.draw.circle(surface, PLAYER_SKIN_COLOR, head, 9)
        pygame.draw.arc(surface, PLAYER_HAIR_COLOR, pygame.Rect(x + 5, y + 1 - bob, w - 10, 22), math.pi, math.tau, 6)
        pygame.draw.circle(surface, PLAYER_HAIR_COLOR, (x + 8, y + 12 - bob), 4)
        pygame.draw.circle(surface, PLAYER_HAIR_COLOR, (x + 22, y + 12 - bob), 4)
        eye_y = head[1] + (1 if self.facing == "down" else -1)
        if self.facing in ("left", "right"):
            eye_x = head[0] + (-3 if self.facing == "left" else 3)
            pygame.draw.circle(surface, (55, 48, 48), (eye_x, eye_y), 1)
        elif self.facing == "down":
            pygame.draw.circle(surface, (55, 48, 48), (head[0] - 3, eye_y), 1)
            pygame.draw.circle(surface, (55, 48, 48), (head[0] + 3, eye_y), 1)
