from datetime import datetime
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from ..core.assignment import AssignmentService
from ..core.enums import AircraftType, Priority
from ..core.exceptions import IncompatibleGateError, NoFreeGateError
from ..core.models import Aircraft, Flight
from ..core.queue import FlightQueue
from ..repositories.in_memory import (
    InMemoryAssignmentRepo,
    InMemoryFlightRepo,
    InMemoryGateRepo,
)
from ..services.notification import NotificationService
from ..services.weather import WeatherService


flight_repo = InMemoryFlightRepo()
gate_repo = InMemoryGateRepo()
assignment_repo = InMemoryAssignmentRepo()
queue = FlightQueue()
weather_service = WeatherService()
notification_service = NotificationService()
assignment_service = AssignmentService(weather_service, notification_service)


def get_flight_repo() -> InMemoryFlightRepo:
    return flight_repo


def get_gate_repo() -> InMemoryGateRepo:
    return gate_repo


def get_assignment_repo() -> InMemoryAssignmentRepo:
    return assignment_repo


def get_assignment_service() -> AssignmentService:
    return assignment_service


# --- Schemas ---

class CreateFlightRequest(BaseModel):
    id: str
    aircraft_id: str
    aircraft_model: str
    aircraft_type: AircraftType
    aircraft_capacity: int
    destination: str
    scheduled_time: datetime
    priority: Priority = Priority.NORMAL


class FlightResponse(BaseModel):
    id: str
    destination: str
    status: str
    gate_id: Optional[str]


class GateResponse(BaseModel):
    id: str
    terminal: str
    type: str
    is_occupied: bool


# --- App ---

app = FastAPI(title="Airport Gate Assignment")


@app.post("/flights", response_model=FlightResponse, status_code=201)
def create_flight(
    req: CreateFlightRequest,
    flights: InMemoryFlightRepo = Depends(get_flight_repo),
    gates: InMemoryGateRepo = Depends(get_gate_repo),
    assignments: InMemoryAssignmentRepo = Depends(get_assignment_repo),
    service: AssignmentService = Depends(get_assignment_service),
):
    aircraft = Aircraft(
        id=req.aircraft_id,
        model=req.aircraft_model,
        type=req.aircraft_type,
        capacity=req.aircraft_capacity,
    )
    flight = Flight(
        id=req.id,
        aircraft=aircraft,
        destination=req.destination,
        scheduled_time=req.scheduled_time,
        priority=req.priority,
    )
    flights.add(flight)

    try:
        assignment = service.assign(flight, gates.list_free(), datetime.utcnow())
        assignments.add(assignment)
        return FlightResponse(
            id=flight.id,
            destination=flight.destination,
            status="assigned",
            gate_id=assignment.gate.id,
        )
    except (NoFreeGateError, IncompatibleGateError):
        queue.add(flight)
        return FlightResponse(
            id=flight.id,
            destination=flight.destination,
            status="queued",
            gate_id=None,
        )


@app.get("/flights/{flight_id}", response_model=FlightResponse)
def get_flight(
    flight_id: str,
    flights: InMemoryFlightRepo = Depends(get_flight_repo),
    assignments: InMemoryAssignmentRepo = Depends(get_assignment_repo),
):
    flight = flights.get(flight_id)
    if flight is None:
        raise HTTPException(status_code=404, detail="Flight not found")
    fa = assignments.list_for_flight(flight_id)
    gate_id = fa[-1].gate.id if fa else None
    return FlightResponse(
        id=flight.id,
        destination=flight.destination,
        status=flight.status.value,
        gate_id=gate_id,
    )


@app.get("/gates", response_model=list[GateResponse])
def list_gates(gates: InMemoryGateRepo = Depends(get_gate_repo)):
    return [
        GateResponse(
            id=g.id,
            terminal=g.terminal,
            type=g.type.value,
            is_occupied=g.is_occupied,
        )
        for g in gates.list_all()
    ]
