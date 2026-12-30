import pytest

from routing.domain.models import RiskLevel
from routing.domain.recommendation import rank_routes, recommend_route, summarize_route
from tests.builders import checkpoint, straight_route, summary


def test_fewest_no_travel_miles_wins_first() -> None:
    risky = summary("Route A", no_travel=5.0)
    severe_but_passable = summary("Route B", severe=80.0, high=20.0)
    result = recommend_route([risky, severe_but_passable])
    assert result.route_name == "Route B"
    assert result.deciding_factor == "noTravelMiles"
    assert result.is_safe


def test_fewest_severe_miles_decides_next() -> None:
    result = recommend_route(
        [summary("Route A", severe=12.0), summary("Route B", severe=3.0, high=90.0)]
    )
    assert result.route_name == "Route B"
    assert result.deciding_factor == "severeMiles"
    assert "fewest Severe miles" in result.reason


def test_fewest_high_miles_decides_when_severe_is_equal() -> None:
    result = recommend_route(
        [summary("Route A", severe=3.0, high=40.0), summary("Route B", severe=3.0, high=10.0)]
    )
    assert result.route_name == "Route B"
    assert result.deciding_factor == "highMiles"


def test_lowest_average_risk_decides_when_miles_are_equal() -> None:
    result = recommend_route(
        [
            summary("Route A", high=10.0, average_risk=0.9, travel_time_seconds=3000),
            summary("Route B", high=10.0, average_risk=0.4, travel_time_seconds=4000),
        ]
    )
    assert result.route_name == "Route B"
    assert result.deciding_factor == "averageRisk"


def test_shortest_travel_time_decides_last() -> None:
    result = recommend_route(
        [
            summary("Route A", average_risk=0.5, travel_time_seconds=9000),
            summary("Route B", average_risk=0.5, travel_time_seconds=7200),
        ]
    )
    assert result.route_name == "Route B"
    assert result.deciding_factor == "travelTime"
    assert "30 min faster" in result.reason


def test_floating_point_noise_in_miles_does_not_decide() -> None:
    result = recommend_route(
        [
            summary("Route A", severe=10.00001, travel_time_seconds=3600),
            summary("Route B", severe=10.0, travel_time_seconds=4200),
        ]
    )
    assert result.route_name == "Route A"
    assert result.deciding_factor == "travelTime"


def test_every_route_with_no_travel_miles_is_not_presented_as_safe() -> None:
    result = recommend_route(
        [summary("Route A", no_travel=20.0), summary("Route B", no_travel=4.0)]
    )
    assert result.route_name == "Route B"
    assert not result.is_safe
    assert result.reason.startswith("No safe route for this departure.")
    assert "least bad" in result.reason


def test_single_route_is_recommended_with_its_own_reason() -> None:
    result = recommend_route([summary("Route A")])
    assert result.route_name == "Route A"
    assert result.deciding_factor == "onlyRoute"


def test_ranking_orders_every_route() -> None:
    ranked = rank_routes(
        [summary("Route A", severe=5.0), summary("Route B"), summary("Route C", high=5.0)]
    )
    assert [s.route_name for s in ranked] == ["Route B", "Route C", "Route A"]


def test_summary_adds_miles_by_level_and_weights_the_average() -> None:
    route = straight_route(distance_miles=100.0)
    checkpoints = [
        checkpoint(RiskLevel.LOW, 25.0),
        checkpoint(RiskLevel.HIGH, 50.0),
        checkpoint(RiskLevel.NO_TRAVEL, 25.0),
    ]
    result = summarize_route(route, checkpoints)
    assert result.miles_at(RiskLevel.HIGH) == 50.0
    assert sum(result.miles_by_level.values()) == pytest.approx(route.distance_miles)
    assert result.average_risk == pytest.approx((0 * 25 + 2 * 50 + 4 * 25) / 100)
