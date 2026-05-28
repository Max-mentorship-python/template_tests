from collections import deque
from typing import Optional

from .enums import Priority
from .models import Flight


class FlightQueue:
    """Очередь рейсов, ожидающих свободный гейт.

    Порядок выдачи:
    - EMERGENCY > DELAYED > NORMAL (по приоритету);
    - внутри одного приоритета — FIFO (кто раньше встал, тот раньше получит).

    Используется, когда в момент создания рейса свободных гейтов нет.
    """

    _ORDER = (Priority.EMERGENCY, Priority.DELAYED, Priority.NORMAL)

    def __init__(self) -> None:
        self._queues: dict[Priority, deque[Flight]] = {
            Priority.EMERGENCY: deque(),
            Priority.DELAYED: deque(),
            Priority.NORMAL: deque(),
        }

    def add(self, flight: Flight) -> None:
        """Добавить рейс в очередь согласно его приоритету."""
        self._queues[flight.priority].append(flight)

    def pop(self) -> Optional[Flight]:
        """Извлечь следующий рейс. Вернёт None, если очередь пуста."""
        for priority in self._ORDER:
            if self._queues[priority]:
                return self._queues[priority].popleft()
        return None

    def peek(self) -> Optional[Flight]:
        """Посмотреть следующий рейс, не извлекая его."""
        for priority in self._ORDER:
            if self._queues[priority]:
                return self._queues[priority][0]
        return None

    def __len__(self) -> int:
        return sum(len(q) for q in self._queues.values())

    def is_empty(self) -> bool:
        return len(self) == 0
