"""Фоновые студенты, добавляющие жизни общим зонам корпуса."""

import math

import pygame

from game.services.asset_manager import AssetManager


class AmbientNPC:
    """Неблокирующая группа студентов с короткими репликами при подходе."""

    def __init__(
        self,
        name: str,
        position: tuple[int, int],
        dialogues: list[str],
        interaction_radius: float = 82.0,
    ) -> None:
        if not dialogues:
            raise ValueError("У NPC должна быть хотя бы одна реплика")
        self.name = name
        self.rect = pygame.Rect(position[0], position[1], 60, 42)
        self.dialogues = tuple(dialogues)
        self.interaction_radius = float(interaction_radius)
        self._dialogue_index = 0
        self._small_font = pygame.font.SysFont("arial", 13, bold=True)
        self._sprite_path = "npc/students_chatting.png"

    def is_near(self, player_rect: pygame.Rect) -> bool:
        distance = pygame.Vector2(self.rect.center).distance_to(player_rect.center)
        return distance <= self.interaction_radius

    def interact(self) -> str:
        """Возвращает следующую реплику, циклически проходя короткий диалог."""
        message = self.dialogues[self._dialogue_index]
        self._dialogue_index = (self._dialogue_index + 1) % len(self.dialogues)
        return message

    def draw(
        self, surface: pygame.Surface, elapsed_time: float, player_rect: pygame.Rect | None = None
    ) -> None:
        bob = round(math.sin(elapsed_time * 1.4 + self.rect.x * 0.01) * 1.5)
        destination = pygame.Rect(
            self.rect.centerx - 49, self.rect.bottom - 53 + bob, 98, 68
        )
        pygame.draw.ellipse(
            surface, (48, 49, 57),
            pygame.Rect(self.rect.centerx - 34, self.rect.bottom - 7, 68, 13),
        )
        AssetManager.blit_contained(surface, self._sprite_path, destination)

        if player_rect is not None and self.is_near(player_rect):
            bubble = pygame.Rect(self.rect.centerx - 16, destination.top - 23, 32, 21)
            pygame.draw.rect(surface, (248, 244, 232), bubble, border_radius=7)
            pygame.draw.rect(surface, (88, 98, 118), bubble, width=1, border_radius=7)
            label = self._small_font.render("E", True, (53, 62, 82))
            surface.blit(label, label.get_rect(center=bubble.center))
        else:
            bubble = self._small_font.render("…", True, (245, 239, 226))
            surface.blit(bubble, bubble.get_rect(center=(self.rect.centerx, destination.top - 8)))
