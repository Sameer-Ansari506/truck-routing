import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

from core.errors import AppError, NoRouteFound
from core.geo import Coordinate
from routing.data.repositories.route_repository import RouteQuery, RouteRepository
from routing.domain.alternatives import distinct_routes, via_points_beside
from routing.domain.models import Route, TripRequest

logger = logging.getLogger(__name__)

TARGET_ROUTE_COUNT = 3
ROUTE_LETTERS = "ABC"


class RouteOptionsFinder:
    """Up to three distinct truck routes, adding detours when the router gives fewer."""

    def __init__(self, routes: RouteRepository) -> None:
        self._routes = routes

    def find(self, trip: TripRequest) -> list[Route]:
        options = distinct_routes(self._routes.find_routes(self._query(trip)))
        if not options:
            raise NoRouteFound("No truck route was found between these places.")
        if len(options) < TARGET_ROUTE_COUNT:
            options = self._add_detours(trip, options)
        return [
            replace(route, name=f"Route {letter}")
            for route, letter in zip(options[:TARGET_ROUTE_COUNT], ROUTE_LETTERS, strict=False)
        ]

    def _add_detours(self, trip: TripRequest, options: list[Route]) -> list[Route]:
        vias = via_points_beside(options[0])
        with ThreadPoolExecutor(max_workers=len(vias)) as pool:
            detours = list(pool.map(lambda via: self._detour(trip, via), vias))
        return distinct_routes([*options, *(route for found in detours for route in found)])

    def _detour(self, trip: TripRequest, via: Coordinate) -> list[Route]:
        try:
            return self._routes.find_routes(self._query(trip, via))
        except AppError as error:
            logger.info("Skipping detour through %s: %s", via, error.message)
            return []

    @staticmethod
    def _query(trip: TripRequest, via: Coordinate | None = None) -> RouteQuery:
        return RouteQuery(
            origin=trip.origin.coordinate,
            destination=trip.destination.coordinate,
            departure=trip.departure,
            load_weight_lb=trip.load_weight_lb,
            via=via,
        )
