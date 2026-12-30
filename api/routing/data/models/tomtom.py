from datetime import datetime
from typing import Any

from core.geo import Coordinate
from core.units import meters_to_miles
from routing.domain.models import Location, Route
from routing.domain.sampling import build_route


def _route_points(route_payload: dict[str, Any]) -> list[Coordinate]:
    return [
        Coordinate(point["latitude"], point["longitude"])
        for leg in route_payload["legs"]
        for point in leg["points"]
    ]


def _elapsed_seconds_by_point(route_payload: dict[str, Any]) -> list[tuple[int, float]]:
    return [
        (mark["pointIndex"], float(mark["travelTimeInSeconds"]))
        for mark in route_payload.get("progress", [])
        if "travelTimeInSeconds" in mark
    ]


def parse_route(route_payload: dict[str, Any], departure: datetime) -> Route:
    summary = route_payload["summary"]
    return build_route(
        points=_route_points(route_payload),
        distance_miles=meters_to_miles(summary["lengthInMeters"]),
        travel_time_seconds=int(summary["travelTimeInSeconds"]),
        departure=departure,
        elapsed_seconds_by_point=_elapsed_seconds_by_point(route_payload),
    )


def parse_routes(payload: dict[str, Any], departure: datetime) -> list[Route]:
    return [parse_route(route, departure) for route in payload.get("routes", [])]


def parse_locations(payload: dict[str, Any]) -> list[Location]:
    return [
        Location(
            label=result["address"]["freeformAddress"],
            coordinate=Coordinate(result["position"]["lat"], result["position"]["lon"]),
        )
        for result in payload.get("results", [])
        if result.get("address", {}).get("freeformAddress") and result.get("position")
    ]
