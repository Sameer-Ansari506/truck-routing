import math
from collections.abc import Sequence

from core.geo import MILES_PER_DEGREE_LATITUDE, Coordinate, miles_per_degree_longitude
from routing.domain.models import CorridorCell, Route
from routing.domain.sampling import position_at

CORRIDOR_HALF_WIDTH_MILES = 30.0
MAX_CORRIDOR_CELLS = 250
MIN_CELL_SIZE_MILES = 5.0
CELL_GROWTH_FACTOR = 1.1


def _route_samples(routes: Sequence[Route], spacing_miles: float) -> list[Coordinate]:
    samples: list[Coordinate] = []
    for route in routes:
        steps = max(1, math.ceil(route.distance_miles / spacing_miles))
        samples.extend(
            position_at(route, route.distance_miles * i / steps) for i in range(steps + 1)
        )
    return samples


def _cells_for_size(
    routes: Sequence[Route], cell_size_miles: float, half_width_miles: float
) -> list[CorridorCell]:
    samples = _route_samples(routes, spacing_miles=cell_size_miles / 2)
    origin_latitude = min(point.latitude for point in samples) - 1.0
    origin_longitude = min(point.longitude for point in samples) - 1.0
    lon_miles = miles_per_degree_longitude(sum(p.latitude for p in samples) / len(samples))
    lat_step = cell_size_miles / MILES_PER_DEGREE_LATITUDE
    lon_step = cell_size_miles / lon_miles
    reach = half_width_miles + cell_size_miles / 2
    reach_in_cells = math.ceil(reach / cell_size_miles)

    occupied: set[tuple[int, int]] = set()
    for point in samples:
        row = math.floor((point.latitude - origin_latitude) / lat_step)
        column = math.floor((point.longitude - origin_longitude) / lon_step)
        for r in range(row - reach_in_cells, row + reach_in_cells + 1):
            for c in range(column - reach_in_cells, column + reach_in_cells + 1):
                dy = (
                    origin_latitude + (r + 0.5) * lat_step - point.latitude
                ) * MILES_PER_DEGREE_LATITUDE
                dx = (origin_longitude + (c + 0.5) * lon_step - point.longitude) * lon_miles
                if dx * dx + dy * dy <= reach * reach:
                    occupied.add((r, c))

    cells = []
    for cell_id, (row, column) in enumerate(sorted(occupied)):
        south = origin_latitude + row * lat_step
        west = origin_longitude + column * lon_step
        cells.append(
            CorridorCell(
                cell_id=cell_id,
                center=Coordinate(south + lat_step / 2, west + lon_step / 2),
                south=south,
                west=west,
                north=south + lat_step,
                east=west + lon_step,
            )
        )
    return cells


def build_corridor_cells(
    routes: Sequence[Route],
    half_width_miles: float = CORRIDOR_HALF_WIDTH_MILES,
    max_cells: int = MAX_CORRIDOR_CELLS,
) -> list[CorridorCell]:
    """A square grid covering everything within `half_width_miles` of any route.

    The first guess at the cell size assumes a single route's corridor; the
    size then grows until the grid fits in `max_cells`, so short trips get finer
    cells than long ones.
    """
    longest = max(route.distance_miles for route in routes)
    single_corridor_area = (longest + 2 * half_width_miles) * 2 * half_width_miles
    cell_size = max(MIN_CELL_SIZE_MILES, math.sqrt(single_corridor_area / max_cells))
    while True:
        cells = _cells_for_size(routes, cell_size, half_width_miles)
        if len(cells) <= max_cells:
            return cells
        cell_size *= CELL_GROWTH_FACTOR
