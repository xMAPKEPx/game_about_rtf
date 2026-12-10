"""Экран результата игровой попытки или экзамена."""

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
    """Показывает исход попытки и предлагает начать заново или выйти в меню."""

    def __init__(self, application) -> None:
        super().__init__(application)
        self.title_font = pygame.font.Font(None, 76)
        self.message_font = pygame.font.Font(None, 30)
        self.button_font = pygame.font.Font(None, 36)

        result = application.result_data
        kind = result.get("kind", "time_out")
        if kind == "exam":
            score = int(result.get("score", 0))
            total = int(result.get("total", 4))
            passed = score >= 3
            self.title = "Зачёт сдан!" if passed else "Зачёт не сдан"
            grade = "отлично" if score == total else "хорошо" if passed else "незачёт"
            self.description = f"Правильных ответов: {score} из {total}. Результат: {grade}."
            self.title_color = (130, 220, 155) if passed else (245, 155, 135)
        else:
            self.title = "Время вышло!"
            self.description = "Не удалось собрать все материалы вовремя. Попробуем ещё раз?"
            self.title_color = (245, 155, 135)

        button_width = 270
        button_x = (WINDOW_WIDTH - button_width) // 2
        self.retry_button = Button(
            x=button_x,
            y=315,
            width=button_width,
            height=58,
            text="Новая попытка",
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
        title = self.title_font.render(self.title, True, self.title_color)
        description = self.message_font.render(self.description, True, MUTED_TEXT_COLOR)
        screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 155)))
        screen.blit(description, description.get_rect(center=(WINDOW_WIDTH // 2, 225)))
        self.retry_button.draw(screen)
        self.menu_button.draw(screen)
