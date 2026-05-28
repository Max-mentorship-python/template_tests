import httpx

from ..core.enums import WeatherCondition


class WeatherService:
    """Клиент к внешнему API прогноза погоды.

    В тестах НИКОГДА не ходим в реальный API — мокаем.
    """

    def __init__(self, base_url: str = "https://api.weather.example.com"):
        self.base_url = base_url

    def get_current_condition(self) -> WeatherCondition:
        response = httpx.get(f"{self.base_url}/current", timeout=5.0)
        response.raise_for_status()
        data = response.json()
        return WeatherCondition(data["condition"])

    async def get_current_condition_async(self) -> WeatherCondition:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/current", timeout=5.0)
            response.raise_for_status()
            data = response.json()
            return WeatherCondition(data["condition"])
