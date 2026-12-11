"""Главное меню игры."""

import pygame

from game.settings import (
    BACKGROUND_COLOR,
    MUTED_TEXT_COLOR,
    TEXT_COLOR,
    WINDOW_WIDTH,
)
from game.states.base_state import BaseState
from game.ui.button import Button


class MenuState(BaseState):
    """Экран главного меню."""

    def __init__(self, application) -> None:
        super().__init__(application)

        self.title_font = pygame.font.Font(None, 76)
        self.subtitle_font = pygame.font.Font(None, 30)
        self.audio_hint_font = pygame.font.Font(None, 23)
        self.button_font = pygame.font.Font(None, 32)

        button_width = 320
        button_height = 54
        button_x = (WINDOW_WIDTH - button_width) // 2

        self.start_button = Button(
            x=button_x,
            y=270,
            width=button_width,
            height=button_height,
            text="Начать игру",
            font=self.button_font,
            on_click=self._start_game,
        )
        self.level_select_button = Button(
            x=button_x, y=337, width=button_width, height=button_height,
            text="Выбор уровня", font=self.button_font,
            on_click=self._open_level_select,
        )
        self.continue_button = Button(
            x=button_x,
            y=404,
            width=button_width,
            height=button_height,
            text="Продолжить кампанию",
            font=self.button_font,
            on_click=self._continue_game,
        )
        self.exit_button = Button(
            x=button_x,
            y=471,
            width=button_width,
            height=button_height,
            text="Выход",
            font=self.button_font,
            on_click=self._exit_game,
        )

    def _start_game(self) -> None:
        """Начинает кампанию с первого уровня."""
        self.application.save_manager.reset_progress()
        self.application.level_manager.reset()
        self.application.change_state("playing")

    def _open_level_select(self) -> None:
        self.application.change_state("level_select")

    def _continue_game(self) -> None:
        """Начинает новую попытку на последнем открытом уровне."""
        level_number = min(
            self.application.save_manager.unlocked_level,
            self.application.level_manager.total_levels,
        )
        self.application.level_manager.set_current_level(level_number)
        self.application.change_state("playing")

    def _exit_game(self) -> None:
        """Завершает приложение."""
        self.application.is_running = False

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if self.start_button.handle_event(event):
                return
            if self.level_select_button.handle_event(event):
                return
            if self.continue_button.handle_event(event):
                return
            if self.exit_button.handle_event(event):
                return

    def update(self, dt: float) -> None:
        # Пока в меню нет анимаций, поэтому обновлять нечего.
        pass

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)

        title = self.title_font.render("Зачёт или жизнь?", True, TEXT_COLOR)
        subtitle = self.subtitle_font.render(
            "Три этажа, три зачёта и сотня отвлечений — справишься?",
            True,
            MUTED_TEXT_COLOR,
        )

        screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 145)))
        screen.blit(subtitle, subtitle.get_rect(center=(WINDOW_WIDTH // 2, 205)))
        audio_hint = self.audio_hint_font.render(
            "M — включить/выключить звук     + / − — громкость",
            True,
            MUTED_TEXT_COLOR,
        )
        screen.blit(audio_hint, audio_hint.get_rect(center=(WINDOW_WIDTH // 2, 238)))

        unlocked = min(
            self.application.save_manager.unlocked_level,
            self.application.level_manager.total_levels,
        )
        self.continue_button.text = f"Продолжить — уровень {unlocked}"
        self.start_button.draw(screen)
        self.level_select_button.draw(screen)
        self.continue_button.draw(screen)
        self.exit_button.draw(screen)
