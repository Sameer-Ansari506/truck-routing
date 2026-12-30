from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from core.geo import Coordinate
from routing.domain.models import Route


@dataclass(frozen=True)
class RouteQuery:
    origin: Coordinate
    destination: Coordinate
    departure: datetime
    load_weight_lb: int
    via: Coordinate | None = None

    def cache_key(self) -> str:
        via = f"{self.via.latitude:.5f},{self.via.longitude:.5f}" if self.via else "-"
        return (
            f"routes:{self.origin.latitude:.5f},{self.origin.longitude:.5f}:"
            f"{self.destination.latitude:.5f},{self.destination.longitude:.5f}:"
            f"{via}:{self.departure.isoformat()}:{self.load_weight_lb}"
        )


class RouteRepository(ABC):
    @abstractmethod
    def find_routes(self, query: RouteQuery) -> list[Route]:
        """Truck routes for the query, best first. Empty if none were found."""
