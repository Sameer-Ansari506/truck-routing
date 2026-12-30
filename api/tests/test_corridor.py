from core.geo import haversine_miles
from routing.domain.corridor import build_corridor_cells
from tests.builders import straight_route


def test_grid_stays_within_the_cell_limit_for_a_long_trip() -> None:
    routes = [
        straight_route(distance_miles=1200.0, bearing=b, name=n) for b, n in [(80, "A"), (100, "B")]
    ]
    cells = build_corridor_cells(routes)
    assert 0 < len(cells) <= 250


def test_grid_covers_the_route_and_its_sides() -> None:
    route = straight_route(distance_miles=200.0)
    cells = build_corridor_cells([route])
    for point in (route.points[0], route.points[10], route.points[-1]):
        nearest = min(haversine_miles(point, cell.center) for cell in cells)
        assert nearest < 10
    assert all(
        min(haversine_miles(cell.center, p) for p in route.points) < 30 + 25 for cell in cells
    )


def test_cell_ids_are_unique_and_sequential() -> None:
    cells = build_corridor_cells([straight_route(distance_miles=300.0)])
    assert [cell.cell_id for cell in cells] == list(range(len(cells)))
