from dataclasses import dataclass
from datetime import UTC, datetime
from functools import lru_cache

import httpx
from django.conf import settings
from django.core.cache import cache

from routing.data.network.open_meteo_client import OpenMeteoClient
from routing.data.network.tomtom_client import TomTomClient
from routing.data.repositories.location_repository import LocationRepository
from routing.data.repositories.open_meteo_weather_repository import OpenMeteoWeatherRepository
from routing.data.repositories.tomtom_location_repository import TomTomLocationRepository
from routing.data.repositories.tomtom_route_repository import TomTomRouteRepository
from routing.services.build_corridor_forecast import CorridorForecastBuilder
from routing.services.plan_trip import TripPlanner
from routing.services.route_options import RouteOptionsFinder


@dataclass(frozen=True)
class Services:
    trip_planner: TripPlanner
    corridor_forecasts: CorridorForecastBuilder
    locations: LocationRepository


def utc_now() -> datetime:
    return datetime.now(UTC)


@lru_cache(maxsize=1)
def get_services() -> Services:
    http = httpx.Client(
        timeout=settings.PROVIDER_TIMEOUT_SECONDS,
        limits=httpx.Limits(max_connections=20),
    )
    tomtom = TomTomClient(settings.TOMTOM_API_KEY, http)
    route_options = RouteOptionsFinder(TomTomRouteRepository(tomtom, cache))
    weather = OpenMeteoWeatherRepository(OpenMeteoClient(http), cache)
    return Services(
        trip_planner=TripPlanner(route_options, weather, utc_now),
        corridor_forecasts=CorridorForecastBuilder(route_options, weather, utc_now),
        locations=TomTomLocationRepository(tomtom, cache),
    )
