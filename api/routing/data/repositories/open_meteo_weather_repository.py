from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor

from django.core.cache import BaseCache

from core.geo import Coordinate
from routing.data.models.open_meteo import parse_forecast
from routing.data.network.open_meteo_client import OpenMeteoClient
from routing.data.repositories.weather_repository import WeatherRepository
from routing.domain.models import ForecastWindow, HourlyForecast

WEATHER_CACHE_SECONDS = 15 * 60
COORDINATE_DECIMALS = 2
LOCATIONS_PER_REQUEST = 50
PARALLEL_REQUESTS = 4


class OpenMeteoWeatherRepository(WeatherRepository):
    def __init__(self, client: OpenMeteoClient, cache: BaseCache) -> None:
        self._client = client
        self._cache = cache

    def hourly_forecasts(
        self, coordinates: Sequence[Coordinate], window: ForecastWindow
    ) -> dict[Coordinate, HourlyForecast]:
        # Points about 1 km apart share one forecast, which matches the
        # resolution of the weather models and removes duplicate lookups.
        rounded = {point: point.rounded(COORDINATE_DECIMALS) for point in coordinates}
        unique = list(dict.fromkeys(rounded.values()))
        keys = {point: self._cache_key(point, window) for point in unique}

        found = self._cache.get_many(list(keys.values()))
        forecasts = {point: found[keys[point]] for point in unique if keys[point] in found}
        missing = [point for point in unique if point not in forecasts]
        fetched = self._fetch(missing, window)
        self._cache.set_many(
            {keys[point]: forecast for point, forecast in fetched.items()}, WEATHER_CACHE_SECONDS
        )
        forecasts.update(fetched)
        return {point: forecasts[rounded[point]] for point in coordinates}

    def _fetch(
        self, points: Sequence[Coordinate], window: ForecastWindow
    ) -> dict[Coordinate, HourlyForecast]:
        batches = [
            points[start : start + LOCATIONS_PER_REQUEST]
            for start in range(0, len(points), LOCATIONS_PER_REQUEST)
        ]
        if not batches:
            return {}
        with ThreadPoolExecutor(max_workers=PARALLEL_REQUESTS) as pool:
            responses = list(
                pool.map(
                    lambda batch: self._client.hourly_forecasts(
                        batch, window.first_hour, window.last_hour
                    ),
                    batches,
                )
            )
        return {
            point: parse_forecast(payload)
            for batch, payloads in zip(batches, responses, strict=True)
            for point, payload in zip(batch, payloads, strict=True)
        }

    @staticmethod
    def _cache_key(point: Coordinate, window: ForecastWindow) -> str:
        return (
            f"weather:{point.latitude:.2f},{point.longitude:.2f}:"
            f"{window.first_hour.isoformat()}:{window.last_hour.isoformat()}"
        )
