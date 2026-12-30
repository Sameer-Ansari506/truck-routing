from collections.abc import Callable
from datetime import datetime, timedelta

from routing.data.repositories.weather_repository import WeatherRepository
from routing.domain.corridor import build_corridor_cells
from routing.domain.models import (
    CellForecast,
    CorridorCell,
    CorridorForecast,
    HourlyForecast,
    TripRequest,
)
from routing.domain.risk import assess_risk
from routing.services.plan_trip import CORRIDOR_HOURS, forecast_window_for
from routing.services.route_options import RouteOptionsFinder


class CorridorForecastBuilder:
    def __init__(
        self,
        route_options: RouteOptionsFinder,
        weather: WeatherRepository,
        now: Callable[[], datetime],
    ) -> None:
        self._route_options = route_options
        self._weather = weather
        self._now = now

    def build(self, trip: TripRequest) -> CorridorForecast:
        routes = self._route_options.find(trip)
        longest = timedelta(seconds=max(route.travel_time_seconds for route in routes))
        window = forecast_window_for(trip.departure, longest, self._now())
        cells = build_corridor_cells(routes)
        forecasts = self._weather.hourly_forecasts([cell.center for cell in cells], window)
        hours = tuple(trip.departure + timedelta(hours=h) for h in range(CORRIDOR_HOURS + 1))
        return CorridorForecast(
            hours=hours,
            cells=tuple(
                _cell_forecast(cell, forecasts[cell.center], hours, trip.load_weight_lb)
                for cell in cells
            ),
        )


def _cell_forecast(
    cell: CorridorCell, forecast: HourlyForecast, hours: tuple[datetime, ...], load_weight_lb: int
) -> CellForecast:
    samples = [forecast.sample_at(hour) for hour in hours]
    return CellForecast(
        cell=cell,
        wind_mph=tuple(sample.wind_mph for sample in samples),
        rain_in_per_hr=tuple(sample.rain_in_per_hr for sample in samples),
        snow_in_per_hr=tuple(sample.snow_in_per_hr for sample in samples),
        levels=tuple(assess_risk(sample, load_weight_lb) for sample in samples),
    )
