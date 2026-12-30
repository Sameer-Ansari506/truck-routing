from datetime import UTC, datetime

from core.geo import Coordinate, destination_point
from routing.domain.models import (
    Checkpoint,
    CheckpointPosition,
    RiskLevel,
    Route,
    RouteSummary,
    WeatherSample,
)
from routing.domain.sampling import build_route

DEPARTURE = datetime(2027, 1, 5, 14, 20, tzinfo=UTC)
START = Coordinate(39.0, -100.0)


def straight_route(
    distance_miles: float = 100.0,
    travel_time_seconds: int = 7200,
    bearing: float = 90.0,
    elapsed_seconds_by_point: list[tuple[int, float]] | None = None,
    name: str = "Route A",
    point_count: int = 21,
) -> Route:
    points = [
        destination_point(START, bearing, distance_miles * i / (point_count - 1))
        for i in range(point_count)
    ]
    route = build_route(
        points=points,
        distance_miles=distance_miles,
        travel_time_seconds=travel_time_seconds,
        departure=DEPARTURE,
        elapsed_seconds_by_point=elapsed_seconds_by_point or [],
    )
    return Route(**{**route.__dict__, "name": name})


def calm_weather(wind_mph: float = 5.0) -> WeatherSample:
    return WeatherSample(
        wind_mph=wind_mph, gust_mph=wind_mph + 5, rain_in_per_hr=0.0, snow_in_per_hr=0.0
    )


def checkpoint(level: RiskLevel, covered_miles: float) -> Checkpoint:
    return Checkpoint(
        position=CheckpointPosition(START, 0.0, DEPARTURE, covered_miles),
        weather=calm_weather(),
        level=level,
    )


def summary(
    name: str,
    travel_time_seconds: int = 3600,
    average_risk: float = 0.0,
    **miles: float,
) -> RouteSummary:
    keys = {"no_travel": RiskLevel.NO_TRAVEL, "severe": RiskLevel.SEVERE, "high": RiskLevel.HIGH}
    miles_by_level = {level: 0.0 for level in RiskLevel}
    for key, value in miles.items():
        miles_by_level[keys[key]] = value
    return RouteSummary(
        route_name=name,
        distance_miles=100.0,
        travel_time_seconds=travel_time_seconds,
        miles_by_level=miles_by_level,
        average_risk=average_risk,
    )
