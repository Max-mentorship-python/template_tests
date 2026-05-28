from typing import Optional

from ..core.models import Assignment, Flight, Gate


class InMemoryFlightRepo:
    def __init__(self) -> None:
        self._flights: dict[str, Flight] = {}

    def add(self, flight: Flight) -> None:
        if flight.id in self._flights:
            raise ValueError(f"Flight {flight.id} already exists")
        self._flights[flight.id] = flight

    def get(self, flight_id: str) -> Optional[Flight]:
        return self._flights.get(flight_id)

    def list_all(self) -> list[Flight]:
        return list(self._flights.values())


class InMemoryGateRepo:
    def __init__(self) -> None:
        self._gates: dict[str, Gate] = {}

    def add(self, gate: Gate) -> None:
        if gate.id in self._gates:
            raise ValueError(f"Gate {gate.id} already exists")
        self._gates[gate.id] = gate

    def get(self, gate_id: str) -> Optional[Gate]:
        return self._gates.get(gate_id)

    def list_all(self) -> list[Gate]:
        return list(self._gates.values())

    def list_free(self) -> list[Gate]:
        return [g for g in self._gates.values() if not g.is_occupied]


class InMemoryAssignmentRepo:
    def __init__(self) -> None:
        self._assignments: list[Assignment] = []

    def add(self, assignment: Assignment) -> None:
        self._assignments.append(assignment)

    def list_for_flight(self, flight_id: str) -> list[Assignment]:
        return [a for a in self._assignments if a.flight.id == flight_id]

    def list_all(self) -> list[Assignment]:
        return list(self._assignments)
