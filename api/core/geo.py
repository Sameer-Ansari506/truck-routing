import math
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise

EARTH_RADIUS_MILES = 3958.7613
MILES_PER_DEGREE_LATITUDE = 69.0


@dataclass(frozen=True)
class Coordinate:
    latitude: float
    longitude: float

    def rounded(self, places: int) -> "Coordinate":
        return Coordinate(round(self.latitude, places), round(self.longitude, places))


def haversine_miles(a: Coordinate, b: Coordinate) -> float:
    lat_a, lat_b = math.radians(a.latitude), math.radians(b.latitude)
    delta_lat = lat_b - lat_a
    delta_lon = math.radians(b.longitude - a.longitude)
    h = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat_a) * math.cos(lat_b) * math.sin(delta_lon / 2) ** 2
    )
    return 2 * EARTH_RADIUS_MILES * math.asin(min(1.0, math.sqrt(h)))


def cumulative_miles(points: Sequence[Coordinate]) -> list[float]:
    totals = [0.0]
    for previous, current in pairwise(points):
        totals.append(totals[-1] + haversine_miles(previous, current))
    return totals


def interpolate(a: Coordinate, b: Coordinate, fraction: float) -> Coordinate:
    return Coordinate(
        a.latitude + (b.latitude - a.latitude) * fraction,
        a.longitude + (b.longitude - a.longitude) * fraction,
    )


def bearing_degrees(a: Coordinate, b: Coordinate) -> float:
    lat_a, lat_b = math.radians(a.latitude), math.radians(b.latitude)
    delta_lon = math.radians(b.longitude - a.longitude)
    x = math.sin(delta_lon) * math.cos(lat_b)
    y = math.cos(lat_a) * math.sin(lat_b) - math.sin(lat_a) * math.cos(lat_b) * math.cos(delta_lon)
    return math.degrees(math.atan2(x, y)) % 360


def destination_point(start: Coordinate, bearing: float, miles: float) -> Coordinate:
    angular_distance = miles / EARTH_RADIUS_MILES
    lat = math.radians(start.latitude)
    lon = math.radians(start.longitude)
    theta = math.radians(bearing)
    end_lat = math.asin(
        math.sin(lat) * math.cos(angular_distance)
        + math.cos(lat) * math.sin(angular_distance) * math.cos(theta)
    )
    end_lon = lon + math.atan2(
        math.sin(theta) * math.sin(angular_distance) * math.cos(lat),
        math.cos(angular_distance) - math.sin(lat) * math.sin(end_lat),
    )
    return Coordinate(math.degrees(end_lat), (math.degrees(end_lon) + 540) % 360 - 180)


def miles_per_degree_longitude(latitude: float) -> float:
    return MILES_PER_DEGREE_LATITUDE * math.cos(math.radians(latitude))


def _offset_from_segment(point: Coordinate, start: Coordinate, end: Coordinate) -> float:
    """Distance from `point` to the segment, in degrees of latitude (flat-earth approximation)."""
    scale = math.cos(math.radians(start.latitude))
    px, py = (point.longitude - start.longitude) * scale, point.latitude - start.latitude
    ex, ey = (end.longitude - start.longitude) * scale, end.latitude - start.latitude
    length_squared = ex * ex + ey * ey
    t = 0.0 if length_squared == 0 else max(0.0, min(1.0, (px * ex + py * ey) / length_squared))
    return math.hypot(px - t * ex, py - t * ey)


def simplify(points: Sequence[Coordinate], tolerance_degrees: float) -> list[Coordinate]:
    """Douglas-Peucker line simplification that keeps both end points."""
    if len(points) < 3:
        return list(points)
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        farthest, max_offset = first, 0.0
        for index in range(first + 1, last):
            offset = _offset_from_segment(points[index], points[first], points[last])
            if offset > max_offset:
                farthest, max_offset = index, offset
        if max_offset > tolerance_degrees:
            keep[farthest] = True
            stack.extend([(first, farthest), (farthest, last)])
    return [point for point, kept in zip(points, keep, strict=True) if kept]
