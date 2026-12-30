from django.core.cache import BaseCache

from core.caching import get_or_compute
from core.units import pounds_to_kilograms
from routing.data.models.tomtom import parse_routes
from routing.data.network.tomtom_client import TomTomClient
from routing.data.repositories.route_repository import RouteQuery, RouteRepository
from routing.domain.models import Route

ROUTE_CACHE_SECONDS = 60 * 60
MAX_ALTERNATIVES = 2


class TomTomRouteRepository(RouteRepository):
    def __init__(self, client: TomTomClient, cache: BaseCache) -> None:
        self._client = client
        self._cache = cache

    def find_routes(self, query: RouteQuery) -> list[Route]:
        return get_or_compute(
            self._cache, query.cache_key(), ROUTE_CACHE_SECONDS, lambda: self._fetch(query)
        )

    def _fetch(self, query: RouteQuery) -> list[Route]:
        locations = [query.origin, *([query.via] if query.via else []), query.destination]
        params = {
            "travelMode": "truck",
            "vehicleCommercial": "true",
            "vehicleWeight": round(pounds_to_kilograms(query.load_weight_lb)),
            "departAt": query.departure.isoformat(timespec="seconds"),
            "routeType": "fastest",
            "traffic": "true",
            "maxAlternatives": 0 if query.via else MAX_ALTERNATIVES,
            "routeRepresentation": "polyline",
            "extendedRouteRepresentation": ["distance", "travelTime"],
        }
        payload = self._client.calculate_route(locations, params)
        return parse_routes(payload, query.departure)
