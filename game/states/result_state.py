"""Экран результата игровой попытки."""

import pygame

from game.settings import (
    BACKGROUND_COLOR,
    MUTED_TEXT_COLOR,
    TEXT_COLOR,
    WINDOW_WIDTH,
)
from game.states.base_state import BaseState
from game.ui.button import Button


class ResultState(BaseState):
    """Показывает победу или неудачу и предлагает повторить попытку."""

    def __init__(self, application) -> None:
        super().__init__(application)
        self.title_font = pygame.font.Font(None, 76)
        self.message_font = pygame.font.Font(None, 30)
        self.button_font = pygame.font.Font(None, 36)

        self.is_won = bool(application.game_won)
        self.title = "Зачёт пока не сдаётся!" if self.is_won else "Время вышло!"
        self.description = (
            "Все материалы собраны. Ты готова к следующему испытанию!"
            if self.is_won
            else "Не удалось собрать все материалы вовремя. Попробуем ещё раз?"
        )

        button_width = 270
        button_x = (WINDOW_WIDTH - button_width) // 2
        self.retry_button = Button(
            x=button_x,
            y=315,
            width=button_width,
            height=58,
            text="Начать заново",
            font=self.button_font,
            on_click=self._restart,
        )
        self.menu_button = Button(
            x=button_x,
            y=390,
            width=button_width,
            height=58,
            text="В главное меню",
            font=self.button_font,
            on_click=self._to_menu,
        )

    def _restart(self) -> None:
        self.application.change_state("playing")

    def _to_menu(self) -> None:
        self.application.change_state("menu")

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if self.retry_button.handle_event(event):
                return
            if self.menu_button.handle_event(event):
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self._to_menu()
                return

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)
        title_color = (130, 220, 155) if self.is_won else (245, 155, 135)
        title = self.title_font.render(self.title, True, title_color)
        description = self.message_font.render(self.description, True, MUTED_TEXT_COLOR)
        screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 155)))
        screen.blit(description, description.get_rect(center=(WINDOW_WIDTH // 2, 225)))
        self.retry_button.draw(screen)
        self.menu_button.draw(screen)
