from datetime import datetime
from typing import List

from ..utils.time_utils import is_turnaround_ok
from .enums import AircraftType, GateType, WeatherCondition
from .exceptions import NoFreeGateError
from .models import Aircraft, Assignment, Flight, Gate


# Матрица совместимости «тип самолёта → разрешённые типы гейтов»
COMPATIBILITY: dict[AircraftType, set[GateType]] = {
    AircraftType.PASSENGER: {GateType.JETBRIDGE, GateType.BUS},
    AircraftType.CARGO: {GateType.CARGO},
    AircraftType.PRIVATE: {GateType.JETBRIDGE, GateType.BUS, GateType.CARGO, GateType.REMOTE},
}


def is_compatible(aircraft: Aircraft, gate: Gate) -> bool:
    """Подходит ли гейт под тип самолёта."""
    return gate.type in COMPATIBILITY[aircraft.type]


def can_park_now(gate: Gate, now: datetime) -> bool:
    """Свободен ли гейт прямо сейчас (учитывая turnaround)."""
    if gate.is_occupied:
        return False
    return is_turnaround_ok(gate.last_freed_at, now)


class AssignmentService:
    """Назначает самолёты на гейты по правилам аэропорта.

    Зависит от двух внешних сервисов:
    - weather_service: проверка погоды (в шторм все идут на REMOTE)
    - notification_service: уведомление пассажиров о номере гейта
    """

    def __init__(self, weather_service, notification_service):
        self.weather = weather_service
        self.notify = notification_service

    def assign(self, flight: Flight, gates: List[Gate], now: datetime) -> Assignment:
        condition = self.weather.get_current_condition()

        if condition == WeatherCondition.STORM:
            # В шторм работают только удалённые стоянки.
            allowed = [g for g in gates if g.type == GateType.REMOTE and can_park_now(g, now)]
        else:
            allowed = [
                g for g in gates
                if is_compatible(flight.aircraft, g) and can_park_now(g, now)
            ]

        if not allowed:
            raise NoFreeGateError(f"No free compatible gate for flight {flight.id}")

        # Выбираем детерминированно: сначала по терминалу, потом по id гейта.
        gate = sorted(allowed, key=lambda g: (g.terminal, g.id))[0]
        gate.is_occupied = True

        self.notify.notify_passengers(flight.id, gate.id)

        return Assignment(flight=flight, gate=gate, assigned_at=now)
