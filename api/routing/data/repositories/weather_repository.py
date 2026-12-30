from abc import ABC, abstractmethod
from collections.abc import Sequence

from core.geo import Coordinate
from routing.domain.models import ForecastWindow, HourlyForecast


class WeatherRepository(ABC):
    @abstractmethod
    def hourly_forecasts(
        self, coordinates: Sequence[Coordinate], window: ForecastWindow
    ) -> dict[Coordinate, HourlyForecast]:
        """An hourly forecast covering `window` for every coordinate given."""
