from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import IntEnum

from core.errors import OutsideForecastWindow
from core.geo import Coordinate

HOUR = timedelta(hours=1)


class RiskLevel(IntEnum):
    LOW = 0
    MODERATE = 1
    HIGH = 2
    SEVERE = 3
    NO_TRAVEL = 4

    @property
    def key(self) -> str:
        return {
            RiskLevel.LOW: "low",
            RiskLevel.MODERATE: "moderate",
            RiskLevel.HIGH: "high",
            RiskLevel.SEVERE: "severe",
            RiskLevel.NO_TRAVEL: "noTravel",
        }[self]

    @property
    def label(self) -> str:
        return {
            RiskLevel.LOW: "Low",
            RiskLevel.MODERATE: "Moderate",
            RiskLevel.HIGH: "High",
            RiskLevel.SEVERE: "Severe",
            RiskLevel.NO_TRAVEL: "No Travel",
        }[self]


@dataclass(frozen=True)
class WeatherSample:
    wind_mph: float
    gust_mph: float
    rain_in_per_hr: float
    snow_in_per_hr: float


def forecast_hour_for(moment: datetime) -> datetime:
    """The forecast hour whose values describe `moment`.

    Open-Meteo reports rain, snowfall and gusts as totals or maximums over the
    hour that ends at the timestamp, so 14:20 is described by the 15:00 value.
    """
    utc_moment = moment.astimezone(UTC)
    hour_start = utc_moment.replace(minute=0, second=0, microsecond=0)
    return hour_start if hour_start == utc_moment else hour_start + HOUR


@dataclass(frozen=True)
class HourlyForecast:
    first_hour: datetime
    wind_mph: tuple[float, ...]
    gust_mph: tuple[float, ...]
    rain_in_per_hr: tuple[float, ...]
    snow_in_per_hr: tuple[float, ...]

    def sample_at(self, moment: datetime) -> WeatherSample:
        index = int((forecast_hour_for(moment) - self.first_hour) / HOUR)
        if not 0 <= index < len(self.wind_mph):
            raise OutsideForecastWindow("Weather forecast is not available for part of this trip.")
        return WeatherSample(
            wind_mph=self.wind_mph[index],
            gust_mph=self.gust_mph[index],
            rain_in_per_hr=self.rain_in_per_hr[index],
            snow_in_per_hr=self.snow_in_per_hr[index],
        )


@dataclass(frozen=True)
class TimeMark:
    miles: float
    elapsed_seconds: float


@dataclass(frozen=True)
class Route:
    points: tuple[Coordinate, ...]
    point_miles: tuple[float, ...]
    time_marks: tuple[TimeMark, ...]
    distance_miles: float
    travel_time_seconds: int
    departure: datetime
    name: str = ""

    @property
    def arrival(self) -> datetime:
        return self.departure + timedelta(seconds=self.travel_time_seconds)


@dataclass(frozen=True)
class CheckpointPosition:
    coordinate: Coordinate
    miles_from_origin: float
    eta: datetime
    covered_miles: float


@dataclass(frozen=True)
class Checkpoint:
    position: CheckpointPosition
    weather: WeatherSample
    level: RiskLevel


@dataclass(frozen=True)
class RouteSummary:
    route_name: str
    distance_miles: float
    travel_time_seconds: int
    miles_by_level: dict[RiskLevel, float]
    average_risk: float

    def miles_at(self, level: RiskLevel) -> float:
        return self.miles_by_level.get(level, 0.0)


@dataclass(frozen=True)
class Recommendation:
    route_name: str
    reason: str
    deciding_factor: str
    is_safe: bool


@dataclass(frozen=True)
class RoutePlan:
    route: Route
    checkpoints: tuple[Checkpoint, ...]
    summary: RouteSummary


@dataclass(frozen=True)
class TripPlan:
    routes: tuple[RoutePlan, ...]
    recommendation: Recommendation
    notice: str | None


@dataclass(frozen=True)
class CorridorCell:
    cell_id: int
    center: Coordinate
    south: float
    west: float
    north: float
    east: float


@dataclass(frozen=True)
class CellForecast:
    cell: CorridorCell
    wind_mph: tuple[float, ...]
    rain_in_per_hr: tuple[float, ...]
    snow_in_per_hr: tuple[float, ...]
    levels: tuple[RiskLevel, ...]


@dataclass(frozen=True)
class CorridorForecast:
    hours: tuple[datetime, ...]
    cells: tuple[CellForecast, ...]


@dataclass(frozen=True)
class Location:
    label: str
    coordinate: Coordinate


@dataclass(frozen=True)
class TripRequest:
    origin: Location
    destination: Location
    departure: datetime
    load_weight_lb: int


FORECAST_DAYS = 16


@dataclass(frozen=True)
class ForecastWindow:
    first_hour: datetime
    last_hour: datetime

    @classmethod
    def covering(cls, departure: datetime, duration: timedelta, now: datetime) -> "ForecastWindow":
        first_hour = departure.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
        last_hour = forecast_hour_for(departure + duration)
        today = now.astimezone(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
        if last_hour > today + timedelta(days=FORECAST_DAYS) - HOUR:
            raise OutsideForecastWindow(
                "This trip runs past the 16-day weather forecast. Choose an earlier departure."
            )
        return cls(first_hour, last_hour)
