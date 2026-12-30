from bisect import bisect_right
from collections.abc import Sequence
from datetime import datetime, timedelta
from itertools import pairwise

from core.geo import Coordinate, cumulative_miles, interpolate
from routing.domain.models import CheckpointPosition, Route, TimeMark

SAMPLE_INTERVALS_MILES = (10, 25, 50)
MIN_FINAL_GAP_MILES = 0.1


def build_route(
    points: Sequence[Coordinate],
    distance_miles: float,
    travel_time_seconds: int,
    departure: datetime,
    elapsed_seconds_by_point: Sequence[tuple[int, float]],
) -> Route:
    """Measure the geometry and attach the router's timings to it.

    Geometry lengths are scaled to the router's distance so checkpoint miles
    match the distance shown to the driver. Without timings, time is spread in
    proportion to distance.
    """
    measured = cumulative_miles(points)
    scale = distance_miles / measured[-1] if measured[-1] > 0 else 0.0
    point_miles = tuple(miles * scale for miles in measured)
    timed = sorted(
        (
            TimeMark(point_miles[index], seconds)
            for index, seconds in elapsed_seconds_by_point
            if 0 <= index < len(points)
        ),
        key=lambda mark: mark.miles,
    )
    marks = [TimeMark(0.0, 0.0), *timed, TimeMark(distance_miles, float(travel_time_seconds))]
    return Route(
        points=tuple(points),
        point_miles=point_miles,
        time_marks=tuple(marks),
        distance_miles=distance_miles,
        travel_time_seconds=travel_time_seconds,
        departure=departure,
    )


def checkpoint_miles(total_miles: float, interval_miles: float) -> list[float]:
    marks = [0.0]
    next_mark = float(interval_miles)
    while total_miles - next_mark >= MIN_FINAL_GAP_MILES:
        marks.append(next_mark)
        next_mark += interval_miles
    marks.append(total_miles)
    return marks


def covered_miles(marks: Sequence[float]) -> list[float]:
    """Each checkpoint stands for half the gap to the neighbour on each side."""
    if len(marks) < 2:
        return [0.0] * len(marks)
    gaps = [after - before for before, after in pairwise(marks)]
    halves_before = [0.0, *(gap / 2 for gap in gaps)]
    halves_after = [*(gap / 2 for gap in gaps), 0.0]
    return [before + after for before, after in zip(halves_before, halves_after, strict=True)]


def position_at(route: Route, miles: float) -> Coordinate:
    index = bisect_right(route.point_miles, miles)
    if index <= 0:
        return route.points[0]
    if index >= len(route.points):
        return route.points[-1]
    start_miles, end_miles = route.point_miles[index - 1], route.point_miles[index]
    span = end_miles - start_miles
    fraction = (miles - start_miles) / span if span > 0 else 0.0
    return interpolate(route.points[index - 1], route.points[index], fraction)


def elapsed_seconds_at(route: Route, miles: float) -> float:
    marks = route.time_marks
    index = bisect_right([mark.miles for mark in marks], miles)
    if index <= 0:
        return marks[0].elapsed_seconds
    if index >= len(marks):
        return marks[-1].elapsed_seconds
    before, after = marks[index - 1], marks[index]
    span = after.miles - before.miles
    fraction = (miles - before.miles) / span if span > 0 else 0.0
    return before.elapsed_seconds + (after.elapsed_seconds - before.elapsed_seconds) * fraction


def plan_checkpoints(route: Route, interval_miles: float) -> list[CheckpointPosition]:
    marks = checkpoint_miles(route.distance_miles, interval_miles)
    return [
        CheckpointPosition(
            coordinate=position_at(route, miles),
            miles_from_origin=miles,
            eta=route.departure + timedelta(seconds=elapsed_seconds_at(route, miles)),
            covered_miles=covered,
        )
        for miles, covered in zip(marks, covered_miles(marks), strict=True)
    ]
