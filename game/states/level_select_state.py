"""Экран выбора уровня с персональной статистикой прохождения."""

import pygame

from game.settings import BACKGROUND_COLOR, MUTED_TEXT_COLOR, PANEL_COLOR, TEXT_COLOR, WINDOW_WIDTH
from game.states.base_state import BaseState
from game.ui.button import Button


class LevelSelectState(BaseState):
    """Показывает доступные уровни, лучший результат и найденные секреты."""

    def __init__(self, application) -> None:
        super().__init__(application)
        self.title_font = pygame.font.Font(None, 64)
        self.level_font = pygame.font.Font(None, 30)
        self.info_font = pygame.font.Font(None, 23)
        self.small_font = pygame.font.Font(None, 21)
        self.buttons: list[Button] = []
        self.back_button = Button(
            x=(WINDOW_WIDTH - 220) // 2, y=470, width=220, height=46,
            text="Назад", font=self.level_font,
            on_click=lambda: self.application.change_state("menu"),
        )
        self._build_level_buttons()

    def _build_level_buttons(self) -> None:
        self.buttons.clear()
        unlocked = self.application.save_manager.unlocked_level
        definitions = self.application.level_manager.definitions
        card_width, card_height, gap = 390, 130, 24
        start_x = (WINDOW_WIDTH - (card_width * 2 + gap)) // 2
        for index, definition in enumerate(definitions):
            column = index % 2
            row = index // 2
            x = start_x + column * (card_width + gap)
            y = 145 + row * (card_height + 20)
            if definition.number <= unlocked:
                callback = lambda number=definition.number: self._select_level(number)
                label = f"Играть: уровень {definition.number}"
            else:
                callback = lambda: None
                label = "Уровень закрыт"
            self.buttons.append(Button(
                x=x + 20, y=y + 84, width=card_width - 40, height=36,
                text=label, font=self.small_font, on_click=callback,
            ))

    def _select_level(self, level_number: int) -> None:
        if level_number > self.application.save_manager.unlocked_level:
            return
        self.application.level_manager.set_current_level(level_number)
        self.application.change_state("playing")

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.application.change_state("menu")
                return
            for button in self.buttons:
                if button.handle_event(event):
                    return
            if self.back_button.handle_event(event):
                return

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)
        title = self.title_font.render("Выбор уровня", True, TEXT_COLOR)
        screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 75)))
        subtitle = self.info_font.render(
            "Статистика сохраняется отдельно для каждой локации",
            True, MUTED_TEXT_COLOR,
        )
        screen.blit(subtitle, subtitle.get_rect(center=(WINDOW_WIDTH // 2, 116)))

        definitions = self.application.level_manager.definitions
        unlocked = self.application.save_manager.unlocked_level
        card_width, card_height, gap = 390, 130, 24
        start_x = (WINDOW_WIDTH - (card_width * 2 + gap)) // 2
        for index, definition in enumerate(definitions):
            column, row = index % 2, index // 2
            x = start_x + column * (card_width + gap)
            y = 145 + row * (card_height + 20)
            rect = pygame.Rect(x, y, card_width, card_height)
            is_unlocked = definition.number <= unlocked
            color = PANEL_COLOR if is_unlocked else (38, 41, 54)
            pygame.draw.rect(screen, color, rect, border_radius=14)
            pygame.draw.rect(screen, (105, 125, 160), rect, width=2, border_radius=14)

            name = self.level_font.render(
                f"{definition.number}. {definition.title}", True,
                TEXT_COLOR if is_unlocked else MUTED_TEXT_COLOR,
            )
            screen.blit(name, (x + 18, y + 13))
            stats = self.application.save_manager.get_level_stats(definition.number)
            secret_found = self.application.save_manager.is_secret_found(definition.number)
            best = f"{stats['best_score']} / 4" if stats["attempts"] else "—"
            secret_text = "Найден" if secret_found else "Не найден"
            lines = (
                f"Лучший результат: {best}",
                f"Тайник: {secret_text}    Попыток: {stats['attempts']}",
            )
            for line_index, line in enumerate(lines):
                rendered = self.info_font.render(line, True, MUTED_TEXT_COLOR)
                screen.blit(rendered, (x + 18, y + 45 + line_index * 22))

        for button in self.buttons:
            button.draw(screen)
        self.back_button.draw(screen)
