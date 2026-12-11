"""Каталог уровней и управление переходами между ними."""

from dataclasses import dataclass
from typing import Any, Type

from game.world.base_level import BaseLevel
from game.world.corridor_level import CorridorLevel
from game.world.level import DormitoryLevel
from game.world.upper_floor_level import UpperFloorLevel


@dataclass(frozen=True)
class LevelDefinition:
    """Данные уровня, не зависящие от игрового цикла."""

    number: int
    title: str
    description: str
    level_factory: Type[BaseLevel]
    exam_questions: tuple[dict[str, Any], ...]


class LevelManager:
    """Хранит каталог локаций и знает, какая из них сейчас активна."""

    def __init__(self) -> None:
        self._definitions = {
            1: LevelDefinition(
                number=1,
                title="Общежитие",
                description="Собери материалы и подготовься к первому зачёту.",
                level_factory=DormitoryLevel,
                exam_questions=(
                    {
                        "text": "Что выведет print(2 + 3 * 4) в Python?",
                        "answers": ("20", "14", "24", "Ошибка"),
                        "correct": 1,
                    },
                    {
                        "text": "Какой тип данных хранит значения True и False?",
                        "answers": ("str", "int", "bool", "list"),
                        "correct": 2,
                    },
                    {
                        "text": "Как добавить элемент в конец списка items?",
                        "answers": (
                            "items.add(x)", "items.append(x)",
                            "items.push(x)", "append(items, x)",
                        ),
                        "correct": 1,
                    },
                    {
                        "text": "Что вернёт len([10, 20, 30])?",
                        "answers": ("2", "3", "30", "Ошибка"),
                        "correct": 1,
                    },
                ),
            ),
            2: LevelDefinition(
                number=2,
                title="Корпус ИРИТ-РТФ — 1 этаж",
                description="Пройди два блока первого этажа и найди материалы.",
                level_factory=CorridorLevel,
                exam_questions=(
                    {
                        "text": "Что произойдёт, если условие if равно False?",
                        "answers": (
                            "Выполнится блок if", "Блок if будет пропущен",
                            "Программа всегда завершится", "Возникнет SyntaxError",
                        ),
                        "correct": 1,
                    },
                    {
                        "text": "Сколько раз выполнится range(4) в цикле for?",
                        "answers": ("3", "4", "5", "Зависит от списка"),
                        "correct": 1,
                    },
                    {
                        "text": "Как получить значение словаря по ключу 'name'?",
                        "answers": (
                            "data.name", "data('name')", "data['name']", "data[0]",
                        ),
                        "correct": 2,
                    },
                    {
                        "text": "Что делает оператор break внутри цикла?",
                        "answers": (
                            "Пропускает одну итерацию", "Завершает цикл",
                            "Начинает цикл заново", "Останавливает Python",
                        ),
                        "correct": 1,
                    },
                ),
            ),
            3: LevelDefinition(
                number=3,
                title="Корпус ИРИТ-РТФ — 2 этаж",
                description="Исследуй второй этаж, два блока и учебные лаборатории.",
                level_factory=UpperFloorLevel,
                exam_questions=(
                    {
                        "text": "Какой оператор используется для целочисленного деления в Python?",
                        "answers": ("/", "//", "%", "**"),
                        "correct": 1,
                    },
                    {
                        "text": "Что делает метод dict.get('key')?",
                        "answers": (
                            "Удаляет ключ", "Возвращает значение или None",
                            "Добавляет новый словарь", "Сортирует словарь",
                        ),
                        "correct": 1,
                    },
                    {
                        "text": "Как объявить функцию в Python?",
                        "answers": ("func", "function", "def", "lambda def"),
                        "correct": 2,
                    },
                    {
                        "text": "Какой тип коллекции не допускает изменения элементов?",
                        "answers": ("list", "dict", "set", "tuple"),
                        "correct": 3,
                    },
                ),
            ),
        }
        self.current_level_number = 1

    @property
    def definitions(self) -> tuple[LevelDefinition, ...]:
        """Все уровни кампании в порядке прохождения."""
        return tuple(self._definitions[number] for number in sorted(self._definitions))

    @property
    def current_definition(self) -> LevelDefinition:
        return self._definitions[self.current_level_number]

    @property
    def total_levels(self) -> int:
        return len(self._definitions)

    @property
    def has_next_level(self) -> bool:
        return self.current_level_number < self.total_levels

    @property
    def is_final_level(self) -> bool:
        return not self.has_next_level

    @property
    def next_definition(self) -> LevelDefinition | None:
        """Описание следующего уровня или None, если кампания завершена."""
        if not self.has_next_level:
            return None
        return self._definitions[self.current_level_number + 1]

    def create_current_level(self) -> BaseLevel:
        """Создаёт новый экземпляр текущего уровня для чистой попытки."""
        return self.current_definition.level_factory()

    def advance(self) -> bool:
        """Переходит к следующему уровню; возвращает False на последнем."""
        if not self.has_next_level:
            return False
        self.current_level_number += 1
        return True

    def set_current_level(self, level_number: int) -> None:
        """Выбирает существующий уровень кампании."""
        if level_number not in self._definitions:
            raise ValueError(f"Неизвестный номер уровня: {level_number}")
        self.current_level_number = level_number

    def reset(self) -> None:
        """Возвращает кампанию к первому уровню."""
        self.current_level_number = 1
