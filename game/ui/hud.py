"""Отрисовка игровой информации (HUD)."""

import pygame

from game.settings import MUTED_TEXT_COLOR, PANEL_COLOR, TEXT_COLOR, WINDOW_WIDTH
from game.systems.objective_manager import ObjectiveManager


class HUD:
    """Показывает прогресс, управление и состояние героини."""

    def __init__(self) -> None:
        self.title_font = pygame.font.SysFont("arial", 25, bold=True)
        self.info_font = pygame.font.SysFont("arial", 18)
        self.hint_font = pygame.font.SysFont("arial", 20, bold=True)

    def draw(
        self,
        screen: pygame.Surface,
        objectives: ObjectiveManager,
        hint: str | None,
        distraction_active: bool = False,
        time_left: str = "03:00",
    ) -> None:
        pygame.draw.rect(screen, PANEL_COLOR, (0, 0, WINDOW_WIDTH, 58))

        title = self.title_font.render("Общежитие — собираем материалы", True, TEXT_COLOR)
        progress = self.info_font.render(
            f"Конспекты: {objectives.collected_count}/{objectives.total_count}",
            True,
            MUTED_TEXT_COLOR,
        )
        controls = self.info_font.render(
            "WASD — движение   E — подобрать   ESC — меню",
            True,
            MUTED_TEXT_COLOR,
        )
        timer_label = self.title_font.render(f"Время: {time_left}", True, TEXT_COLOR)

        screen.blit(title, (24, 5))
        screen.blit(progress, (WINDOW_WIDTH - progress.get_width() - 24, 8))
        screen.blit(controls, (24, 34))
        screen.blit(timer_label, timer_label.get_rect(midtop=(WINDOW_WIDTH // 2 + 35, 5)))

        if distraction_active:
            status = self.info_font.render("ВНИМАНИЕ РАССЕЯНО", True, (255, 190, 110))
            status_x = WINDOW_WIDTH - status.get_width() - 24
            screen.blit(status, (status_x, 34))

        if hint:
            text = self.hint_font.render(hint, True, TEXT_COLOR)
            background = pygame.Rect(0, 0, text.get_width() + 30, 42)
            background.center = (WINDOW_WIDTH // 2, 520)
            pygame.draw.rect(screen, PANEL_COLOR, background, border_radius=9)
            screen.blit(text, text.get_rect(center=background.center))
