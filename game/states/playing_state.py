"""Игровая сцена: общий игровой цикл для всех локаций."""

import pygame

from game.entities.player import Player
from game.settings import BACKGROUND_COLOR, WINDOW_SIZE
from game.states.base_state import BaseState
from game.systems.camera import Camera
from game.systems.objective_manager import ObjectiveManager
from game.systems.timer import GameTimer
from game.ui.hud import HUD


class PlayingState(BaseState):
    """Универсальная игровая сцена с камерой для карт любого размера."""

    DISTRACTION_DURATION = 2.8
    DISTRACTION_SPEED_MULTIPLIER = 0.55

    def __init__(self, application) -> None:
        super().__init__(application)

        self.level_number = self.application.level_manager.current_level_number
        self.application.save_manager.record_attempt(self.level_number)
        self.level = self.application.level_manager.create_current_level()
        if self.level.secret is not None and self.application.save_manager.is_secret_found(self.level_number):
            self.level.secret.reveal()
        self.player = Player(position=self.level.player_start_position)
        self.objectives = ObjectiveManager(
            {item.item_id for item in self.level.collectibles}
        )
        self.hud = HUD()
        self.timer = GameTimer(self.level.time_limit)

        # Мир рисуется в собственной поверхности. Камера затем показывает
        # только прямоугольную область размером с окно игры.
        self.world_surface = pygame.Surface(self.level.world_size)
        self.camera = Camera(self.level.world_size, WINDOW_SIZE)
        self.camera.update(self.player.rect)

        self.message = self.level.title + ": собери все необходимые материалы."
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
                    self._try_interact()

    def _try_interact(self) -> None:
        """Сначала пробует подобрать материал, затем открыть тайник."""
        item = self.level.find_nearby_collectible(self.player.rect)
        if item is not None:
            if self.objectives.collect(item):
                self.application.audio_manager.play_sfx("pickup")
                self.message = f"Получено: {item.title}!"
                self.message_timer = 2.0
                if self.objectives.is_complete:
                    self.message = "Все материалы собраны. Пора на зачёт!"
                    self.message_timer = 1.5
                    self.application.change_state("exam")
            return

        secret = self.level.find_nearby_secret(self.player.rect)
        if secret is not None and secret.reveal():
            self.application.audio_manager.play_sfx("secret")
            self.timer.add_time(secret.reward_seconds)
            self.application.save_manager.mark_secret_found(self.level_number)
            self.message = f"Секрет найден! +{int(secret.reward_seconds)} секунд."
            self.message_timer = 3.0
            return

        npc = self.level.find_nearby_npc(self.player.rect)
        if npc is not None:
            self.message = f"{npc.name}: {npc.interact()}"
            self.message_timer = 4.0
            return

        self.message = "Рядом нет предметов, тайников или студентов. Подойди поближе."
        self.message_timer = 1.8

    def _update_distractors(self, dt: float) -> None:
        """Обновляет отвлечения и активирует ближайшее доступное."""
        for distractor in self.level.distractors:
            distractor.update(dt)

        if self.distraction_timer > 0.0:
            self.distraction_timer = max(0.0, self.distraction_timer - dt)
            if self.distraction_timer == 0.0:
                self.active_distractor = None
                self.application.audio_manager.play_sfx("distractor_end")
                self.message = "Соберись! Возвращаемся к делу."
                self.message_timer = 2.0
            return

        for distractor in self.level.distractors:
            if distractor.is_ready and distractor.is_near(self.player.rect):
                distractor.activate()
                self.application.audio_manager.play_sfx("distractor")
                self.active_distractor = distractor
                self.distraction_timer = self.DISTRACTION_DURATION
                self.message = distractor.message
                self.message_timer = self.DISTRACTION_DURATION
                break

    def update(self, dt: float) -> None:
        self.timer.update(dt)
        if self.timer.is_finished:
            self.application.audio_manager.play_sfx("timeout")
            self.application.result_data = {
                "kind": "time_out",
                "level_number": self.application.level_manager.current_level_number,
            }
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
        self.camera.update(self.player.rect)
        self.message_timer = max(0.0, self.message_timer - dt)

    def draw(self, screen: pygame.Surface) -> None:
        self.world_surface.fill(BACKGROUND_COLOR)
        self.level.draw(
            self.world_surface,
            elapsed_time=self.elapsed_time,
            player_rect=self.player.rect,
        )
        self.player.draw(self.world_surface)

        screen.fill(BACKGROUND_COLOR)
        screen.blit(self.world_surface, (0, 0), self.camera.viewport_rect)

        nearby_item = self.level.find_nearby_collectible(self.player.rect)
        nearby_secret = self.level.find_nearby_secret(self.player.rect)
        nearby_npc = self.level.find_nearby_npc(self.player.rect)
        hint = None
        if self.distraction_timer > 0.0 and self.active_distractor is not None:
            hint = f"Отвлечение: {self.active_distractor.title}"
        elif nearby_item is not None:
            hint = f"E — подобрать: {nearby_item.title}"
        elif nearby_secret is not None:
            hint = "E — открыть тайник"
        elif self.message_timer > 0:
            hint = self.message
        elif nearby_npc is not None:
            hint = f"E — поговорить: {nearby_npc.name}"
        elif self.objectives.is_complete:
            hint = "Все материалы собраны!"

        self.hud.draw(
            screen,
            self.objectives,
            hint,
            distraction_active=self.distraction_timer > 0.0,
            time_left=self.timer.formatted_time,
            level_title=(
                f"Уровень {self.application.level_manager.current_level_number}: "
                f"{self.level.title.replace('Корпус ', '')}"
            ),
        )
