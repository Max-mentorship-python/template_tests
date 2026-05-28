from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .enums import AircraftType, FlightStatus, GateType, Priority


@dataclass
class Aircraft:
    id: str
    model: str
    type: AircraftType
    capacity: int


@dataclass
class Gate:
    id: str
    terminal: str
    type: GateType
    is_occupied: bool = False
    last_freed_at: Optional[datetime] = None


@dataclass
class Flight:
    id: str
    aircraft: Aircraft
    destination: str
    scheduled_time: datetime
    priority: Priority = Priority.NORMAL
    status: FlightStatus = FlightStatus.SCHEDULED


@dataclass
class Assignment:
    flight: Flight
    gate: Gate
    assigned_at: datetime
