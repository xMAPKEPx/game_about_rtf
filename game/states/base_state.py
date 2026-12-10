"""Базовый интерфейс для всех игровых состояний."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from game.application import Application


class BaseState(ABC):
    """Общий интерфейс экранов игры.

    Все состояния умеют обрабатывать события, обновлять логику и рисовать
    себя. Методы on_enter/on_exit нужны для действий при переключении экранов.
    """

    def __init__(self, application: "Application") -> None:
        self.application = application

    def on_enter(self) -> None:
        """Вызывается один раз при переходе в это состояние."""

    def on_exit(self) -> None:
        """Вызывается один раз перед выходом из этого состояния."""

    @abstractmethod
    def handle_events(self, events: list[pygame.event.Event]) -> None:
        """Обрабатывает события Pygame: клавиатуру, мышь и т. д."""
        raise NotImplementedError

    @abstractmethod
    def update(self, dt: float) -> None:
        """Обновляет логику состояния; dt — время с прошлого кадра в секундах."""
        raise NotImplementedError

    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None:
        """Рисует состояние на переданной поверхности."""
        raise NotImplementedError
