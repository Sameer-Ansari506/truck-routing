from collections.abc import Sequence
from datetime import timedelta

from core.geo import Coordinate, destination_point
from routing.data.repositories.location_repository import LocationRepository
from routing.data.repositories.route_repository import RouteQuery, RouteRepository
from routing.data.repositories.weather_repository import WeatherRepository
from routing.domain.models import ForecastWindow, HourlyForecast, Location, Route
from routing.domain.sampling import build_route


class FakeRouteRepository(RouteRepository):
    """Three straight routes fanning out from the origin, at different speeds."""

    def __init__(self, bearings: Sequence[float] = (80.0, 90.0, 100.0)) -> None:
        self.bearings = bearings
        self.queries: list[RouteQuery] = []

    def find_routes(self, query: RouteQuery) -> list[Route]:
        self.queries.append(query)
        if query.via:
            return []
        return [
            self._route(query, bearing, distance_miles=200 + 10 * i, hours=3.5 + i * 0.25)
            for i, bearing in enumerate(self.bearings)
        ]

    @staticmethod
    def _route(query: RouteQuery, bearing: float, distance_miles: float, hours: float) -> Route:
        points = [
            destination_point(query.origin, bearing, distance_miles * i / 40) for i in range(41)
        ]
        return build_route(
            points=points,
            distance_miles=distance_miles,
            travel_time_seconds=int(hours * 3600),
            departure=query.departure,
            elapsed_seconds_by_point=[],
        )


class FakeWeatherRepository(WeatherRepository):
    def __init__(self, wind_mph: float = 5.0) -> None:
        self.wind_mph = wind_mph
        self.requested: list[Coordinate] = []

    def hourly_forecasts(
        self, coordinates: Sequence[Coordinate], window: ForecastWindow
    ) -> dict[Coordinate, HourlyForecast]:
        self.requested.extend(coordinates)
        hours = int((window.last_hour - window.first_hour) / timedelta(hours=1)) + 1
        forecast = HourlyForecast(
            first_hour=window.first_hour,
            wind_mph=(self.wind_mph,) * hours,
            gust_mph=(self.wind_mph + 10,) * hours,
            rain_in_per_hr=(0.0,) * hours,
            snow_in_per_hr=(0.0,) * hours,
        )
        return {point: forecast for point in coordinates}


class FakeLocationRepository(LocationRepository):
    def search(self, query: str) -> list[Location]:
        return [Location("Denver, CO", Coordinate(39.74, -104.99))]
