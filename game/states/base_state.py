"""Базовый интерфейс для всех игровых состояний."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from game.application import Application


class BaseState(ABC):
    """Общий интерфейс состояний: события, обновление и отрисовка."""

    def __init__(self, application: "Application") -> None:
        self.application = application

    @abstractmethod
    def handle_events(self, events: list[pygame.event.Event]) -> None:
        """Обрабатывает события Pygame: клавиатуру, мышь и т. д."""
        raise NotImplementedError

    @abstractmethod
    def update(self, dt: float) -> None:
        """Обновляет логику состояния. dt — время прошедшее с прошлого кадра."""
        raise NotImplementedError

    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None:
        """Рисует состояние на переданной поверхности."""
        raise NotImplementedError
