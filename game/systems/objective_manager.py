"""Управление целью текущего уровня и собранными материалами."""

from game.entities.collectible import Collectible


class ObjectiveManager:
    """Хранит прогресс сбора, не отвечая за отрисовку или управление игроком."""

    def __init__(self, required_item_ids: set[str]) -> None:
        self._required_item_ids = set(required_item_ids)
        self._collected_item_ids: set[str] = set()

    @property
    def collected_count(self) -> int:
        return len(self._collected_item_ids)

    @property
    def total_count(self) -> int:
        return len(self._required_item_ids)

    @property
    def is_complete(self) -> bool:
        return self._required_item_ids.issubset(self._collected_item_ids)

    @property
    def collected_item_ids(self) -> set[str]:
        """Возвращает копию, чтобы внешний код не менял внутреннее состояние."""
        return set(self._collected_item_ids)

    def collect(self, item: Collectible) -> bool:
        """Регистрирует предмет. False означает повторный/ненужный сбор."""
        if item.item_id not in self._required_item_ids:
            return False
        if item.item_id in self._collected_item_ids or item.is_collected:
            return False

        item.mark_collected()
        self._collected_item_ids.add(item.item_id)
        return True
