from django.core.cache import BaseCache

from core.caching import get_or_compute
from routing.data.models.tomtom import parse_locations
from routing.data.network.tomtom_client import TomTomClient
from routing.data.repositories.location_repository import LocationRepository
from routing.domain.models import Location

LOCATION_CACHE_SECONDS = 24 * 60 * 60
SUGGESTION_LIMIT = 5


class TomTomLocationRepository(LocationRepository):
    def __init__(self, client: TomTomClient, cache: BaseCache) -> None:
        self._client = client
        self._cache = cache

    def search(self, query: str) -> list[Location]:
        normalized = " ".join(query.lower().split())
        return get_or_compute(
            self._cache,
            f"locations:{normalized}",
            LOCATION_CACHE_SECONDS,
            lambda: self._fetch(normalized),
        )

    def _fetch(self, query: str) -> list[Location]:
        payload = self._client.fuzzy_search(
            query,
            {
                "typeahead": "true",
                "limit": SUGGESTION_LIMIT,
                "countrySet": "US",
                "idxSet": "Geo,PAD,Addr,Str",
            },
        )
        return parse_locations(payload)
