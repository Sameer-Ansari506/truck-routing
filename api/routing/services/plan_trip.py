from collections.abc import Callable
from datetime import datetime, timedelta

from routing.data.repositories.weather_repository import WeatherRepository
from routing.domain.models import (
    Checkpoint,
    ForecastWindow,
    RoutePlan,
    TripPlan,
    TripRequest,
)
from routing.domain.recommendation import recommend_route, summarize_route
from routing.domain.risk import assess_risk
from routing.domain.sampling import plan_checkpoints
from routing.services.route_options import TARGET_ROUTE_COUNT, RouteOptionsFinder

CORRIDOR_HOURS = 48


def forecast_window_for(
    departure: datetime, longest_trip: timedelta, now: datetime
) -> ForecastWindow:
    """One window for checkpoints and the corridor, so their weather caches line up."""
    return ForecastWindow.covering(
        departure, max(longest_trip, timedelta(hours=CORRIDOR_HOURS)), now
    )


class TripPlanner:
    def __init__(
        self,
        route_options: RouteOptionsFinder,
        weather: WeatherRepository,
        now: Callable[[], datetime],
    ) -> None:
        self._route_options = route_options
        self._weather = weather
        self._now = now

    def plan(self, trip: TripRequest, interval_miles: int) -> TripPlan:
        routes = self._route_options.find(trip)
        longest = timedelta(seconds=max(route.travel_time_seconds for route in routes))
        window = forecast_window_for(trip.departure, longest, self._now())
        positions = {route.name: plan_checkpoints(route, interval_miles) for route in routes}
        forecasts = self._weather.hourly_forecasts(
            [
                position.coordinate
                for route_positions in positions.values()
                for position in route_positions
            ],
            window,
        )

        plans = []
        for route in routes:
            checkpoints = []
            for position in positions[route.name]:
                weather = forecasts[position.coordinate].sample_at(position.eta)
                checkpoints.append(
                    Checkpoint(position, weather, assess_risk(weather, trip.load_weight_lb))
                )
            plans.append(RoutePlan(route, tuple(checkpoints), summarize_route(route, checkpoints)))

        return TripPlan(
            routes=tuple(plans),
            recommendation=recommend_route([plan.summary for plan in plans]),
            notice=_missing_routes_notice(len(plans)),
        )


def _missing_routes_notice(route_count: int) -> str | None:
    if route_count >= TARGET_ROUTE_COUNT:
        return None
    noun = "route" if route_count == 1 else "routes"
    return f"Only {route_count} distinct {noun} could be found for this trip."
