from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from core.errors import ProviderUnavailable
from core.units import CM_PER_INCH
from routing.domain.models import HourlyForecast

INCHES_PER_UNIT = {"inch": 1.0, "mm": 1 / (10 * CM_PER_INCH), "cm": 1 / CM_PER_INCH}
MPH_PER_UNIT = {"mp/h": 1.0, "mph": 1.0, "km/h": 0.621371}


def _converted(values: Sequence[float | None], unit: str, factors: dict[str, float]) -> list[float]:
    if unit not in factors:
        raise ProviderUnavailable(f"The weather service returned an unexpected unit: {unit}.")
    return [(value or 0.0) * factors[unit] for value in values]


def parse_forecast(location_payload: dict[str, Any]) -> HourlyForecast:
    """Read one location's hourly forecast in mph and inches per hour.

    Units are read from `hourly_units` rather than assumed, because snowfall is
    documented in centimetres and only switches to inches with the inch setting.
    Rain includes showers, which Open-Meteo reports separately.
    """
    hourly = location_payload["hourly"]
    units = location_payload["hourly_units"]
    rain = _converted(hourly["rain"], units["rain"], INCHES_PER_UNIT)
    showers = _converted(hourly["showers"], units["showers"], INCHES_PER_UNIT)
    return HourlyForecast(
        first_hour=datetime.fromtimestamp(hourly["time"][0], tz=UTC),
        wind_mph=tuple(_converted(hourly["wind_speed_10m"], units["wind_speed_10m"], MPH_PER_UNIT)),
        gust_mph=tuple(_converted(hourly["wind_gusts_10m"], units["wind_gusts_10m"], MPH_PER_UNIT)),
        rain_in_per_hr=tuple(r + s for r, s in zip(rain, showers, strict=True)),
        snow_in_per_hr=tuple(_converted(hourly["snowfall"], units["snowfall"], INCHES_PER_UNIT)),
    )
