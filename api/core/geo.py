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
