"""Игровая сцена: сбор материалов и борьба с отвлечениями."""

import pygame

from game.entities.player import Player
from game.settings import BACKGROUND_COLOR, PLAYER_START_POSITION
from game.states.base_state import BaseState
from game.systems.objective_manager import ObjectiveManager
from game.systems.timer import GameTimer
from game.ui.hud import HUD
from game.world.level import Level


class PlayingState(BaseState):
    """Первая локация с управлением героиней и игровыми объектами."""

    DISTRACTION_DURATION = 2.8
    DISTRACTION_SPEED_MULTIPLIER = 0.55
    GAME_DURATION = 180.0

    def __init__(self, application) -> None:
        super().__init__(application)
        self.level = Level()
        self.player = Player(position=PLAYER_START_POSITION)
        self.objectives = ObjectiveManager({item.item_id for item in self.level.collectibles})
        self.hud = HUD()
        self.timer = GameTimer(self.GAME_DURATION)
        self.message = "Собери материалы и постарайся не отвлекаться."
        self.message_timer = 3.5
        self.distraction_timer = 0.0
        self.active_distractor = None
        self.elapsed_time = 0.0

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
        if item is not None:
            if self.objectives.collect(item):
                self.message = f"Получено: {item.title}!"
                self.message_timer = 2.0
                if self.objectives.is_complete:
                    self.message = "Материалы собраны. Пора на зачёт!"
                    self.message_timer = 1.5
                    self.application.change_state("exam")
            return

        secret = self.level.find_nearby_secret(self.player.rect)
        if secret is not None and secret.reveal():
            self.timer.add_time(secret.reward_seconds)
            self.message = f"Тайник найден! +{int(secret.reward_seconds)} секунд."
            self.message_timer = 3.0
            return

        self.message = "Рядом нет материалов. Подойди поближе."
        self.message_timer = 1.8

    def _update_distractors(self, dt: float) -> None:
        """Обновляет отвлечения и активирует ближайшее доступное."""
        for distractor in self.level.distractors:
            distractor.update(dt)

        if self.distraction_timer > 0.0:
            self.distraction_timer = max(0.0, self.distraction_timer - dt)
            if self.distraction_timer == 0.0:
                self.active_distractor = None
                self.message = "Соберись! Возвращаемся к конспектам."
                self.message_timer = 2.0
            return

        for distractor in self.level.distractors:
            if distractor.is_ready and distractor.is_near(self.player.rect):
                distractor.activate()
                self.active_distractor = distractor
                self.distraction_timer = self.DISTRACTION_DURATION
                self.message = distractor.message
                self.message_timer = self.DISTRACTION_DURATION
                break

    def update(self, dt: float) -> None:
        self.timer.update(dt)
        if self.timer.is_finished:
            self.application.result_data = {"kind": "time_out"}
            self.application.change_state("result")
            return

        self.elapsed_time += dt
        self._update_distractors(dt)

        speed_multiplier = (
            self.DISTRACTION_SPEED_MULTIPLIER
            if self.distraction_timer > 0.0
            else 1.0
        )
        self.player.update(
            dt=dt,
            bounds=self.level.bounds,
            obstacles=self.level.obstacles,
            speed_multiplier=speed_multiplier,
        )
        self.message_timer = max(0.0, self.message_timer - dt)

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)
        self.level.draw(
            screen,
            elapsed_time=self.elapsed_time,
            player_rect=self.player.rect,
        )
        self.player.draw(screen)

        nearby_item = self.level.find_nearby_collectible(self.player.rect)
        hint = None
        if self.distraction_timer > 0.0:
            hint = f"Отвлечение: {self.active_distractor.title}"
        elif nearby_item is not None:
            hint = f"E — подобрать: {nearby_item.title}"
        elif self.level.find_nearby_secret(self.player.rect) is not None:
            hint = "E — проверить тайник"
        elif self.message_timer > 0:
            hint = self.message
        elif self.objectives.is_complete:
            hint = "Все материалы собраны!"

        self.hud.draw(
            screen,
            self.objectives,
            hint,
            distraction_active=self.distraction_timer > 0.0,
            time_left=self.timer.formatted_time,
        )
