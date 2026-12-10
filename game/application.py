"""Управление окном, игровым циклом и переключением состояний."""

import pygame

from game.settings import FPS, WINDOW_SIZE, WINDOW_TITLE
from game.states.base_state import BaseState
from game.states.menu_state import MenuState
from game.states.playing_state import PlayingState


class Application:
    """Главный объект приложения Pygame."""

    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()

        self.is_running = True

        # Application знает, какие состояния доступны в игре.
        # Сами состояния не создают друг друга напрямую.
        self._state_types: dict[str, type[BaseState]] = {
            "menu": MenuState,
            "playing": PlayingState,
        }
        self.current_state: BaseState
        self.change_state("menu")

    def change_state(self, state_name: str) -> None:
        """Создаёт и устанавливает состояние по его имени."""
        state_type = self._state_types.get(state_name)
        if state_type is None:
            raise ValueError(f"Неизвестное состояние игры: {state_name}")

        self.current_state = state_type(self)

    def run(self) -> None:
        """Запускает основной игровой цикл."""
        while self.is_running:
            # dt — время между кадрами в секундах.
            # Благодаря dt движение не зависит напрямую от FPS.
            dt = self.clock.tick(FPS) / 1000.0
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    self.is_running = False

            if not self.is_running:
                break

            self.current_state.handle_events(events)
            self.current_state.update(dt)
            self.current_state.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
