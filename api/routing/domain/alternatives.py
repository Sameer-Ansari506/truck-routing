import math
from collections.abc import Sequence

from core.geo import (
    MILES_PER_DEGREE_LATITUDE,
    Coordinate,
    bearing_degrees,
    destination_point,
    haversine_miles,
)
from routing.domain.models import Route
from routing.domain.sampling import position_at

VIA_OFFSET_SHARE = 0.15
MIN_VIA_OFFSET_MILES = 15.0
MAX_VIA_OFFSET_MILES = 60.0
OVERLAP_TOLERANCE_MILES = 1.0
DUPLICATE_OVERLAP_SHARE = 0.9
OVERLAP_SAMPLES = 40


def via_points_beside(route: Route) -> list[Coordinate]:
    """Two points offset to the left and right of the route's midpoint."""
    origin, destination = route.points[0], route.points[-1]
    midpoint = position_at(route, route.distance_miles / 2)
    offset = min(
        MAX_VIA_OFFSET_MILES,
        max(MIN_VIA_OFFSET_MILES, haversine_miles(origin, destination) * VIA_OFFSET_SHARE),
    )
    heading = bearing_degrees(origin, destination)
    return [
        destination_point(midpoint, (heading - 90) % 360, offset),
        destination_point(midpoint, (heading + 90) % 360, offset),
    ]


def _grid_key(point: Coordinate) -> tuple[int, int]:
    step = OVERLAP_TOLERANCE_MILES / MILES_PER_DEGREE_LATITUDE
    return math.floor(point.latitude / step), math.floor(point.longitude / step)


def _occupied_grid(route: Route) -> set[tuple[int, int]]:
    steps = max(1, math.ceil(route.distance_miles / (OVERLAP_TOLERANCE_MILES / 2)))
    return {
        _grid_key(position_at(route, route.distance_miles * i / steps)) for i in range(steps + 1)
    }


def _overlap_share(route: Route, other: Route) -> float:
    """Share of points on `route` that lie within about a mile of `other`."""
    occupied = _occupied_grid(other)
    near = 0
    for i in range(OVERLAP_SAMPLES + 1):
        row, column = _grid_key(position_at(route, route.distance_miles * i / OVERLAP_SAMPLES))
        if any((row + dr, column + dc) in occupied for dr in (-1, 0, 1) for dc in (-1, 0, 1)):
            near += 1
    return near / (OVERLAP_SAMPLES + 1)


def is_near_duplicate(route: Route, other: Route) -> bool:
    return (
        _overlap_share(route, other) >= DUPLICATE_OVERLAP_SHARE
        and _overlap_share(other, route) >= DUPLICATE_OVERLAP_SHARE
    )


def distinct_routes(routes: Sequence[Route]) -> list[Route]:
    kept: list[Route] = []
    for route in routes:
        if not any(is_near_duplicate(route, existing) for existing in kept):
            kept.append(route)
    return kept
