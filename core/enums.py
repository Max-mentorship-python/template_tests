from enum import Enum


class AircraftType(str, Enum):
    PASSENGER = "passenger"
    CARGO = "cargo"
    PRIVATE = "private"


class GateType(str, Enum):
    JETBRIDGE = "jetbridge"   # с телескопическим трапом
    BUS = "bus"               # автобусный (без трапа)
    CARGO = "cargo"           # грузовой
    REMOTE = "remote"         # удалённая стоянка


class FlightStatus(str, Enum):
    SCHEDULED = "scheduled"
    ASSIGNED = "assigned"
    BOARDING = "boarding"
    DEPARTED = "departed"
    CANCELLED = "cancelled"


class Priority(str, Enum):
    EMERGENCY = "emergency"   # высший приоритет
    DELAYED = "delayed"       # задержанный рейс
    NORMAL = "normal"         # плановый


class WeatherCondition(str, Enum):
    CLEAR = "clear"
    RAIN = "rain"
    STORM = "storm"
