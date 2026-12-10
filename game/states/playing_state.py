"""Временный игровой экран для проверки переключения состояний."""

import pygame

from game.settings import BACKGROUND_COLOR, MUTED_TEXT_COLOR, TEXT_COLOR, WINDOW_WIDTH
from game.states.base_state import BaseState


class PlayingState(BaseState):
    """Пока это заглушка будущего игрового уровня."""

    def __init__(self, application) -> None:
        super().__init__(application)
        self.title_font = pygame.font.Font(None, 58)
        self.info_font = pygame.font.Font(None, 30)

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.application.change_state("menu")
                return

    def update(self, dt: float) -> None:
        # Здесь позже появятся обновление персонажа, объектов и таймера.
        pass

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)

        title = self.title_font.render("Подготовка к зачёту", True, TEXT_COLOR)
        info = self.info_font.render(
            "Игровой уровень пока находится в разработке",
            True,
            MUTED_TEXT_COLOR,
        )
        hint = self.info_font.render("Нажми ESC, чтобы вернуться в меню", True, MUTED_TEXT_COLOR)

        screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 190)))
        screen.blit(info, info.get_rect(center=(WINDOW_WIDTH // 2, 260)))
        screen.blit(hint, hint.get_rect(center=(WINDOW_WIDTH // 2, 320)))
