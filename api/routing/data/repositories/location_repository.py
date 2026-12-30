from abc import ABC, abstractmethod

from routing.domain.models import Location


class LocationRepository(ABC):
    @abstractmethod
    def search(self, query: str) -> list[Location]:
        """Address suggestions for the text the driver typed."""
