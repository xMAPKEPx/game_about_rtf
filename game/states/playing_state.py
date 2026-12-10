"""Игровая сцена: сбор учебных материалов в комнате общежития."""

import pygame

from game.entities.player import Player
from game.settings import BACKGROUND_COLOR, PLAYER_START_POSITION
from game.states.base_state import BaseState
from game.systems.objective_manager import ObjectiveManager
from game.ui.hud import HUD
from game.world.level import Level


class PlayingState(BaseState):
    """Первая локация с управлением героиней и сбором предметов."""

    def __init__(self, application) -> None:
        super().__init__(application)
        self.level = Level()
        self.player = Player(position=PLAYER_START_POSITION)
        self.objectives = ObjectiveManager({item.item_id for item in self.level.collectibles})
        self.hud = HUD()
        self.message = "Найди конспекты и подойди к ним, чтобы подобрать."
        self.message_timer = 3.5

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.application.change_state("menu")
                    return
                if event.key in (pygame.K_e, pygame.K_RETURN):
                    self._try_collect_item()

    def _try_collect_item(self) -> None:
        item = self.level.find_nearby_collectible(self.player.rect)
        if item is None:
            self.message = "Рядом нет материалов. Подойди поближе."
            self.message_timer = 1.8
            return

        if self.objectives.collect(item):
            self.message = f"Получено: {item.title}!"
            self.message_timer = 2.0
            if self.objectives.is_complete:
                self.message = "Все материалы собраны! Можно готовиться к зачёту."
                self.message_timer = 5.0

    def update(self, dt: float) -> None:
        self.player.update(
            dt=dt,
            bounds=self.level.bounds,
            obstacles=self.level.obstacles,
        )
        self.message_timer = max(0.0, self.message_timer - dt)

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)
        self.level.draw(screen)
        self.player.draw(screen)

        nearby_item = self.level.find_nearby_collectible(self.player.rect)
        hint = None
        if nearby_item is not None:
            hint = f"E — подобрать: {nearby_item.title}"
        elif self.message_timer > 0:
            hint = self.message
        elif self.objectives.is_complete:
            hint = "Все материалы собраны!"

        self.hud.draw(screen, self.objectives, hint)
