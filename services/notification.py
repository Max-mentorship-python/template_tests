import httpx


class NotificationService:
    """Сервис рассылки уведомлений пассажирам о номере гейта."""

    def __init__(self, base_url: str = "https://notify.internal"):
        self.base_url = base_url

    def notify_passengers(self, flight_id: str, gate_id: str) -> None:
        response = httpx.post(
            f"{self.base_url}/notify",
            json={"flight_id": flight_id, "gate_id": gate_id},
            timeout=5.0,
        )
        response.raise_for_status()

    async def notify_passengers_async(self, flight_id: str, gate_id: str) -> None:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/notify",
                json={"flight_id": flight_id, "gate_id": gate_id},
                timeout=5.0,
            )
            response.raise_for_status()
