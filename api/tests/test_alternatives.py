from core.geo import haversine_miles
from routing.domain.alternatives import distinct_routes, is_near_duplicate, via_points_beside
from tests.builders import straight_route


def test_same_road_is_a_near_duplicate() -> None:
    assert is_near_duplicate(straight_route(name="A"), straight_route(name="B", point_count=51))


def test_diverging_roads_are_distinct() -> None:
    assert not is_near_duplicate(straight_route(bearing=90), straight_route(bearing=80))


def test_distinct_routes_drops_duplicates_and_keeps_order() -> None:
    routes = [
        straight_route(name="A"),
        straight_route(name="B"),
        straight_route(bearing=70, name="C"),
    ]
    assert [route.name for route in distinct_routes(routes)] == ["A", "C"]


def test_via_points_lie_on_both_sides_of_the_midpoint() -> None:
    route = straight_route(distance_miles=200.0, bearing=90)
    left, right = via_points_beside(route)
    assert left.latitude > route.points[10].latitude > right.latitude
    assert haversine_miles(left, route.points[10]) > 15
