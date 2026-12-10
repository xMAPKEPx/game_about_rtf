"""Игровая сцена: первая комната общежития."""

import pygame

from game.entities.player import Player
from game.settings import (
    BACKGROUND_COLOR,
    MUTED_TEXT_COLOR,
    PANEL_COLOR,
    PLAYER_START_POSITION,
    TEXT_COLOR,
    WINDOW_WIDTH,
)
from game.states.base_state import BaseState
from game.world.level import Level


class PlayingState(BaseState):
    """Первая исследуемая локация с управляемой героиней."""

    def __init__(self, application) -> None:
        super().__init__(application)

        self.level = Level()
        self.player = Player(position=PLAYER_START_POSITION)

        self.title_font = pygame.font.SysFont("arial", 27, bold=True)
        self.info_font = pygame.font.SysFont("arial", 19)

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.application.change_state("menu")
                return

    def update(self, dt: float) -> None:
        self.player.update(
            dt=dt,
            bounds=self.level.bounds,
            obstacles=self.level.obstacles,
        )

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)
        self.level.draw(screen)
        self.player.draw(screen)

        # Верхняя информационная панель.
        pygame.draw.rect(screen, PANEL_COLOR, (0, 0, WINDOW_WIDTH, 58))
        title = self.title_font.render("Общежитие — комната героини", True, TEXT_COLOR)
        controls = self.info_font.render(
            "WASD / стрелки — движение     ESC — главное меню",
            True,
            MUTED_TEXT_COLOR,
        )
        screen.blit(title, (28, 7))
        screen.blit(controls, (28, 34))

        hint = self.info_font.render(
            "Осмотрись: скоро здесь появятся конспекты и отвлекающие факторы.",
            True,
            TEXT_COLOR,
        )
        screen.blit(hint, hint.get_rect(center=(WINDOW_WIDTH // 2, 520)))
