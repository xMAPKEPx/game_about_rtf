"""Экран результата уровня и управление продолжением кампании."""

import pygame

from game.settings import BACKGROUND_COLOR, MUTED_TEXT_COLOR, TEXT_COLOR, WINDOW_WIDTH
from game.states.base_state import BaseState
from game.ui.button import Button


class ResultState(BaseState):
    """Показывает исход попытки и доступные действия."""

    def __init__(self, application) -> None:
        super().__init__(application)
        self.title_font = pygame.font.Font(None, 76)
        self.message_font = pygame.font.Font(None, 30)
        self.button_font = pygame.font.Font(None, 34)
        self.title_color = (245, 155, 135)

        result = application.result_data
        kind = result.get("kind", "time_out")
        level_manager = self.application.level_manager
        current_level = level_manager.current_definition
        self.can_continue = False
        self.campaign_completed = False

        if kind == "exam":
            score = int(result.get("score", 0))
            total = int(result.get("total", 4))
            passed = score >= 3

            if not passed:
                self.title = "Зачёт не сдан"
                self.description = f"Правильных ответов: {score} из {total}. Попробуй ещё раз."
            elif level_manager.has_next_level:
                next_level = level_manager.next_definition
                assert next_level is not None
                self.title = "Уровень пройден!"
                self.description = (
                    f"Правильных ответов: {score} из {total}. "
                    f"Дальше: {next_level.title}. {next_level.description}"
                )
                self.can_continue = True
            else:
                self.title = "Игра пройдена!"
                self.campaign_completed = True
                self.description = (
                    f"Правильных ответов: {score} из {total}. "
                    "Ты справилась со всеми испытаниями!"
                )

            self.title_color = (130, 220, 155) if passed else (245, 155, 135)
        else:
            self.title = "Время вышло!"
            self.description = (
                f"На уровне «{current_level.title}» не удалось собрать все материалы. "
                "Попробуем ещё раз?"
            )

        button_width = 290
        button_x = (WINDOW_WIDTH - button_width) // 2
        if self.can_continue:
            self.retry_button = Button(
                x=button_x, y=300, width=button_width, height=52,
                text="Повторить уровень", font=self.button_font,
                on_click=self._restart,
            )
            self.continue_button = Button(
                x=button_x, y=365, width=button_width, height=52,
                text="Следующий уровень", font=self.button_font,
                on_click=self._continue,
            )
            self.menu_button = Button(
                x=button_x, y=430, width=button_width, height=52,
                text="В главное меню", font=self.button_font,
                on_click=self._to_menu,
            )
        else:
            retry_label = "Начать заново" if self.campaign_completed else "Повторить уровень"
            self.retry_button = Button(
                x=button_x, y=335, width=button_width, height=56,
                text=retry_label, font=self.button_font,
                on_click=self._restart,
            )
            self.continue_button = None
            self.menu_button = Button(
                x=button_x, y=405, width=button_width, height=56,
                text="В главное меню", font=self.button_font,
                on_click=self._to_menu,
            )

    def _restart(self) -> None:
        """Создаёт новую попытку на текущем уровне или кампанию сначала."""
        if self.campaign_completed:
            self.application.level_manager.reset()
        self.application.change_state("playing")

    def _continue(self) -> None:
        """Открывает следующий уровень, если он есть."""
        if self.application.level_manager.advance():
            self.application.change_state("playing")

    def _to_menu(self) -> None:
        self.application.change_state("menu")

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if self.retry_button.handle_event(event):
                return
            if self.continue_button is not None and self.continue_button.handle_event(event):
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
        screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 125)))

        # Переносим описание на несколько строк, чтобы длинное название локации
        # или сообщение о продолжении не выходило за границы окна.
        words = self.description.split()
        lines: list[str] = []
        current_line = ""
        for word in words:
            candidate = f"{current_line} {word}".strip()
            if self.message_font.size(candidate)[0] <= WINDOW_WIDTH - 100:
                current_line = candidate
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)

        for index, line in enumerate(lines):
            rendered = self.message_font.render(line, True, MUTED_TEXT_COLOR)
            screen.blit(
                rendered,
                rendered.get_rect(center=(WINDOW_WIDTH // 2, 200 + index * 34)),
            )

        self.retry_button.draw(screen)
        if self.continue_button is not None:
            self.continue_button.draw(screen)
        self.menu_button.draw(screen)
