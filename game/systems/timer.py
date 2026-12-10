"""Игровой таймер обратного отсчёта."""


class GameTimer:
    """Отсчитывает оставшееся игровое время в секундах."""

    def __init__(self, duration: float) -> None:
        if duration <= 0:
            raise ValueError("Длительность таймера должна быть положительной")
        self.duration = float(duration)
        self.remaining_time = float(duration)

    @property
    def is_finished(self) -> bool:
        return self.remaining_time <= 0.0

    @property
    def formatted_time(self) -> str:
        """Возвращает время в формате ММ:СС."""
        total_seconds = max(0, int(self.remaining_time + 0.999))
        minutes, seconds = divmod(total_seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"

    def update(self, dt: float) -> None:
        """Уменьшает таймер, не позволяя ему уйти ниже нуля."""
        if dt < 0:
            raise ValueError("dt не может быть отрицательным")
        self.remaining_time = max(0.0, self.remaining_time - dt)

    def add_time(self, seconds: float) -> None:
        """Добавляет бонусное время, например за найденный тайник."""
        if seconds < 0:
            raise ValueError("Добавляемое время не может быть отрицательным")
        self.remaining_time += seconds

    def reset(self) -> None:
        """Возвращает таймер к исходной длительности."""
        self.remaining_time = self.duration
