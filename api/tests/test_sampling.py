from itertools import pairwise

import pytest

from routing.domain.sampling import (
    checkpoint_miles,
    covered_miles,
    elapsed_seconds_at,
    plan_checkpoints,
)
from tests.builders import DEPARTURE, straight_route


@pytest.mark.parametrize("interval", [10, 25, 50])
def test_checkpoints_are_spaced_by_the_interval(interval: int) -> None:
    marks = checkpoint_miles(237.4, interval)
    gaps = [after - before for before, after in pairwise(marks)]
    assert all(gap == pytest.approx(interval) for gap in gaps[:-1])
    assert 0 < gaps[-1] <= interval


def test_origin_and_destination_are_checkpoints() -> None:
    marks = checkpoint_miles(237.4, 25)
    assert marks[0] == 0.0
    assert marks[-1] == 237.4


def test_no_duplicate_final_checkpoint_when_distance_is_a_multiple() -> None:
    assert checkpoint_miles(100.0, 25) == [0.0, 25.0, 50.0, 75.0, 100.0]


def test_short_trip_has_only_origin_and_destination() -> None:
    assert checkpoint_miles(7.0, 10) == [0.0, 7.0]


@pytest.mark.parametrize(
    ("distance", "interval"), [(237.4, 10), (237.4, 25), (100.0, 50), (7.0, 50)]
)
def test_covered_miles_add_up_to_route_distance(distance: float, interval: int) -> None:
    covered = covered_miles(checkpoint_miles(distance, interval))
    assert sum(covered) == pytest.approx(distance)


def test_each_checkpoint_covers_half_the_gap_on_each_side() -> None:
    assert covered_miles([0.0, 10.0, 20.0, 25.0]) == [5.0, 10.0, 7.5, 2.5]


def test_etas_increase_along_the_route() -> None:
    route = straight_route(distance_miles=237.4, travel_time_seconds=4 * 3600)
    etas = [checkpoint.eta for checkpoint in plan_checkpoints(route, 10)]
    assert etas == sorted(etas)
    assert len(set(etas)) == len(etas)
    assert etas[0] == DEPARTURE
    assert etas[-1] == route.arrival


def test_eta_uses_router_timings_between_points() -> None:
    # The first half of this route is slow (90 min for 50 mi), the second fast (30 min).
    route = straight_route(
        distance_miles=100.0,
        travel_time_seconds=7200,
        elapsed_seconds_by_point=[(10, 5400)],
    )
    assert elapsed_seconds_at(route, 25.0) == pytest.approx(2700)
    assert elapsed_seconds_at(route, 50.0) == pytest.approx(5400)
    assert elapsed_seconds_at(route, 75.0) == pytest.approx(6300)


def test_eta_falls_back_to_distance_share_without_timings() -> None:
    route = straight_route(distance_miles=100.0, travel_time_seconds=7200)
    assert elapsed_seconds_at(route, 25.0) == pytest.approx(1800)


def test_checkpoint_positions_follow_the_geometry() -> None:
    route = straight_route(distance_miles=100.0)
    positions = plan_checkpoints(route, 50)
    assert positions[0].coordinate == route.points[0]
    assert positions[-1].coordinate == route.points[-1]
    assert positions[1].coordinate.longitude == pytest.approx(route.points[10].longitude, abs=1e-6)
