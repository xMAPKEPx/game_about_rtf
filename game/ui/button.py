"""Переиспользуемая кнопка интерфейса."""

from collections.abc import Callable

import pygame

from game.settings import BUTTON_COLOR, BUTTON_HOVER_COLOR, TEXT_COLOR


class Button:
    """Прямоугольная кнопка с реакцией на наведение и нажатие мыши."""

    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        font: pygame.font.Font,
        on_click: Callable[[], None],
    ) -> None:
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.on_click = on_click

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Обрабатывает клик. Возвращает True, если кнопка была нажата."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
                return True
        return False

    def draw(self, screen: pygame.Surface) -> None:
        is_hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        color = BUTTON_HOVER_COLOR if is_hovered else BUTTON_COLOR

        pygame.draw.rect(screen, color, self.rect, border_radius=12)
        pygame.draw.rect(screen, TEXT_COLOR, self.rect, width=2, border_radius=12)

        label = self.font.render(self.text, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=self.rect.center))
