"""Управление окном, игровым циклом и переключением состояний."""

from collections.abc import Callable

import pygame

from game.settings import FPS, MAX_DELTA_TIME, WINDOW_SIZE, WINDOW_TITLE
from game.services.database import Database
from game.services.save_manager import SaveManager
from game.states.base_state import BaseState
from game.states.exam_state import ExamState
from game.states.menu_state import MenuState
from game.states.level_select_state import LevelSelectState
from game.states.playing_state import PlayingState
from game.states.result_state import ResultState
from game.world.level_manager import LevelManager


StateFactory = Callable[["Application"], BaseState]


class Application:
    """Главный объект приложения Pygame."""

    def __init__(self) -> None:
        pygame.init()
        pygame.font.init()

        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.is_running = True
        self.result_data: dict[str, int | str] = {"kind": "time_out"}
        self.level_manager = LevelManager()
        self.save_manager = SaveManager(Database("database/game_progress.sqlite3"))
        self.level_manager.set_current_level(min(self.save_manager.unlocked_level, self.level_manager.total_levels))

        # Реестр экранов. Для добавления нового состояния достаточно
        # зарегистрировать его здесь и запросить переход по имени.
        self._state_factories: dict[str, StateFactory] = {
            "menu": MenuState,
            "level_select": LevelSelectState,
            "playing": PlayingState,
            "exam": ExamState,
            "result": ResultState,
        }

        self._current_state: BaseState | None = None
        self._pending_state_name: str | None = "menu"
        self._apply_pending_state()

    @property
    def current_state(self) -> BaseState:
        """Текущее состояние. Свойство гарантирует, что оно уже создано."""
        if self._current_state is None:
            raise RuntimeError("Игровое состояние ещё не создано")
        return self._current_state

    def change_state(self, state_name: str) -> None:
        """Запрашивает переключение состояния.

        Переход применяется в безопасной точке игрового цикла, а не посреди
        обработки события или обновления объекта.
        """
        if state_name not in self._state_factories:
            raise ValueError(f"Неизвестное состояние игры: {state_name}")
        self._pending_state_name = state_name

    def _apply_pending_state(self) -> None:
        """Применяет отложенный переход и вызывает lifecycle-методы состояний."""
        if self._pending_state_name is None:
            return

        state_name = self._pending_state_name
        self._pending_state_name = None
        state_factory = self._state_factories[state_name]

        if self._current_state is not None:
            self._current_state.on_exit()

        self._current_state = state_factory(self)
        self._current_state.on_enter()

    def run(self) -> None:
        """Запускает основной игровой цикл."""
        try:
            while self.is_running:
                # dt делает движение независимым от количества FPS.
                # Ограничение не даёт персонажу резко переместиться после паузы ОС.
                dt = min(self.clock.tick(FPS) / 1000.0, MAX_DELTA_TIME)
                events = pygame.event.get()

                for event in events:
                    if event.type == pygame.QUIT:
                        self.is_running = False
                        break

                if not self.is_running:
                    break

                self.current_state.handle_events(events)
                self._apply_pending_state()

                if not self.is_running:
                    break

                self.current_state.update(dt)
                self._apply_pending_state()
                self.current_state.draw(self.screen)
                pygame.display.flip()
        finally:
            if self._current_state is not None:
                self._current_state.on_exit()
                self._current_state = None
            pygame.quit()
