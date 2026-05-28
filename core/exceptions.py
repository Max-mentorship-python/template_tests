class AirportError(Exception):
    """Base for all airport service errors."""


class IncompatibleGateError(AirportError):
    """Aircraft type is incompatible with gate type."""


class GateOccupiedError(AirportError):
    """Gate is currently occupied by another aircraft."""


class TurnaroundTooShortError(AirportError):
    """Not enough time since last aircraft left this gate."""


class NoFreeGateError(AirportError):
    """No suitable free gates available at this time."""
