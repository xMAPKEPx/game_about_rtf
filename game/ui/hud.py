"""Отрисовка игровой информации (HUD)."""

import pygame

from game.settings import MUTED_TEXT_COLOR, PANEL_COLOR, TEXT_COLOR, WINDOW_WIDTH
from game.systems.objective_manager import ObjectiveManager


class HUD:
    """Показывает прогресс, управление и состояние героини."""

    def __init__(self) -> None:
        self.title_font = pygame.font.SysFont("arial", 19, bold=True)
        self.timer_font = pygame.font.SysFont("arial", 22, bold=True)
        self.info_font = pygame.font.SysFont("arial", 16)
        self.hint_font = pygame.font.SysFont("arial", 20, bold=True)

    def draw(
        self,
        screen: pygame.Surface,
        objectives: ObjectiveManager,
        hint: str | None,
        distraction_active: bool = False,
        time_left: str = "03:00",
        level_title: str = "Общежитие",
    ) -> None:
        """Рисует HUD в две строки, не допуская пересечения подписей."""
        pygame.draw.rect(screen, PANEL_COLOR, (0, 0, WINDOW_WIDTH, 58))

        title = self.title_font.render(level_title, True, TEXT_COLOR)
        # Левая зона HUD ограничена, чтобы длинное название этажа
        # не пересекалось с таймером в центре.
        if title.get_width() > 350:
            compact_title = level_title
            while compact_title and self.title_font.size(compact_title + "…")[0] > 350:
                compact_title = compact_title[:-1]
            title = self.title_font.render(compact_title + "…", True, TEXT_COLOR)
        timer_label = self.timer_font.render(f"Время: {time_left}", True, TEXT_COLOR)
        progress = self.info_font.render(
            f"Материалы: {objectives.collected_count}/{objectives.total_count}",
            True,
            MUTED_TEXT_COLOR,
        )
        controls = self.info_font.render(
            "WASD / стрелки — движение   E — действие   ESC — меню   M — звук",
            True,
            MUTED_TEXT_COLOR,
        )

        # Первая строка: название слева, таймер по центру, прогресс справа.
        screen.blit(title, (24, 4))
        screen.blit(timer_label, timer_label.get_rect(midtop=(WINDOW_WIDTH // 2, 4)))
        screen.blit(progress, progress.get_rect(midright=(WINDOW_WIDTH - 24, 9)))

        # Вторая строка: управление слева и состояние справа.
        screen.blit(controls, (24, 34))
        if distraction_active:
            status = self.info_font.render(
                "ВНИМАНИЕ РАССЕЯНО",
                True,
                (255, 190, 110),
            )
            screen.blit(status, status.get_rect(midright=(WINDOW_WIDTH - 24, 43)))

        if hint:
            hint_font = self.hint_font
            text = hint_font.render(hint, True, TEXT_COLOR)
            if text.get_width() > WINDOW_WIDTH - 40:
                hint_font = pygame.font.SysFont("arial", 17, bold=True)
                text = hint_font.render(hint, True, TEXT_COLOR)

            background = pygame.Rect(0, 0, text.get_width() + 30, 42)
            background.center = (WINDOW_WIDTH // 2, 520)
            pygame.draw.rect(screen, PANEL_COLOR, background, border_radius=9)
            screen.blit(text, text.get_rect(center=background.center))
