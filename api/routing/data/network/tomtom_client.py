from collections.abc import Mapping, Sequence
from typing import Any
from urllib.parse import quote

import httpx

from core.errors import NoRouteFound
from core.geo import Coordinate
from routing.data.network.http_errors import send_request, unavailable_error

ROUTING = "routing"
SEARCH = "address search"
UNROUTABLE_CODES = {"NO_ROUTE_FOUND", "MAP_MATCHING_FAILURE", "CANNOT_RESTORE_BASEROUTE"}

QueryParams = Mapping[str, str | int | Sequence[str]]


class TomTomClient:
    base_url = "https://api.tomtom.com"

    def __init__(self, api_key: str, http: httpx.Client) -> None:
        self._api_key = api_key
        self._http = http

    def calculate_route(
        self, locations: Sequence[Coordinate], params: QueryParams
    ) -> dict[str, Any]:
        path = ":".join(f"{point.latitude:.6f},{point.longitude:.6f}" for point in locations)
        url = f"{self.base_url}/routing/1/calculateRoute/{path}/json"
        response = send_request(ROUTING, lambda: self._http.get(url, params=self._with_key(params)))
        if response.status_code == 400:
            code = response.json().get("detailedError", {}).get("code", "")
            if code in UNROUTABLE_CODES:
                raise NoRouteFound(
                    "No truck route was found between these places. Try addresses closer to a road."
                )
        if response.status_code != 200:
            raise unavailable_error(ROUTING, response)
        return response.json()

    def fuzzy_search(self, query: str, params: QueryParams) -> dict[str, Any]:
        url = f"{self.base_url}/search/2/search/{quote(query, safe='')}.json"
        response = send_request(SEARCH, lambda: self._http.get(url, params=self._with_key(params)))
        if response.status_code != 200:
            raise unavailable_error(SEARCH, response)
        return response.json()

    def _with_key(self, params: QueryParams) -> dict[str, Any]:
        return {**params, "key": self._api_key}
