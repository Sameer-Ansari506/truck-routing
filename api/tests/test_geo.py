from core.geo import simplify
from tests.builders import straight_route


def test_simplify_keeps_the_ends_and_drops_collinear_points() -> None:
    route = straight_route(distance_miles=100.0, bearing=0, point_count=101)
    simplified = simplify(list(route.points), 0.0003)
    assert simplified[0] == route.points[0]
    assert simplified[-1] == route.points[-1]
    assert len(simplified) == 2
