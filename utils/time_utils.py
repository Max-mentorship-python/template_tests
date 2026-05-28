from datetime import datetime
from typing import Optional

# Минимальное время между двумя стоянками на одном гейте.
MIN_TURNAROUND_MINUTES = 30


def calculate_turnaround(last_departure: datetime, now: datetime) -> int:
    """Возвращает количество минут с момента предыдущего отбытия (округлённо вниз).

    Если now раньше last_departure — возвращает 0.
    """
    delta = now - last_departure
    return max(0, int(delta.total_seconds() // 60))


def is_turnaround_ok(
    last_departure: Optional[datetime],
    now: datetime,
    min_minutes: int = MIN_TURNAROUND_MINUTES,
) -> bool:
    """Достаточно ли прошло времени, чтобы гейт можно было занять снова.

    Если гейт ещё не использовался (last_departure is None) — возвращает True.
    """
    if last_departure is None:
        return True
    return calculate_turnaround(last_departure, now) >= min_minutes
