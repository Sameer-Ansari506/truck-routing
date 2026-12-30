from datetime import UTC, datetime

import pytest

from core.errors import ProviderUnavailable
from routing.data.models.open_meteo import parse_forecast
from routing.data.models.tomtom import parse_routes

FIRST_HOUR = int(datetime(2027, 1, 5, 14, tzinfo=UTC).timestamp())


def _open_meteo(snow_unit: str, snowfall: list[float]) -> dict:
    return {
        "hourly_units": {
            "time": "unixtime",
            "wind_speed_10m": "mp/h",
            "wind_gusts_10m": "mp/h",
            "rain": "inch",
            "showers": "inch",
            "snowfall": snow_unit,
        },
        "hourly": {
            "time": [FIRST_HOUR, FIRST_HOUR + 3600],
            "wind_speed_10m": [10.0, 20.0],
            "wind_gusts_10m": [15.0, 30.0],
            "rain": [0.05, 0.1],
            "showers": [0.02, None],
            "snowfall": snowfall,
        },
    }


def test_snowfall_in_inches_is_used_as_is() -> None:
    forecast = parse_forecast(_open_meteo("inch", [0.6, 1.2]))
    assert forecast.snow_in_per_hr == (0.6, 1.2)


def test_snowfall_in_centimetres_is_converted_to_inches() -> None:
    forecast = parse_forecast(_open_meteo("cm", [2.54, 5.08]))
    assert forecast.snow_in_per_hr == pytest.approx((1.0, 2.0))


def test_rain_includes_showers_and_missing_values_count_as_zero() -> None:
    forecast = parse_forecast(_open_meteo("inch", [0.0, 0.0]))
    assert forecast.rain_in_per_hr == pytest.approx((0.07, 0.1))
    assert forecast.first_hour == datetime(2027, 1, 5, 14, tzinfo=UTC)


def test_unknown_unit_is_rejected() -> None:
    with pytest.raises(ProviderUnavailable):
        parse_forecast(_open_meteo("ft", [0.0, 0.0]))


def test_tomtom_route_uses_progress_timings() -> None:
    payload = {
        "routes": [
            {
                "summary": {"lengthInMeters": 160_934, "travelTimeInSeconds": 7200},
                "legs": [
                    {
                        "points": [
                            {"latitude": 39.0, "longitude": -100.0},
                            {"latitude": 39.0, "longitude": -99.5},
                            {"latitude": 39.0, "longitude": -98.0},
                        ]
                    }
                ],
                "progress": [
                    {"pointIndex": 0, "distanceInMeters": 0, "travelTimeInSeconds": 0},
                    {"pointIndex": 1, "distanceInMeters": 40_000, "travelTimeInSeconds": 3600},
                    {"pointIndex": 2, "distanceInMeters": 160_934, "travelTimeInSeconds": 7200},
                ],
            }
        ]
    }
    departure = datetime(2027, 1, 5, 14, tzinfo=UTC)
    route = parse_routes(payload, departure)[0]
    assert route.distance_miles == pytest.approx(100.0, abs=0.01)
    assert route.arrival == datetime(2027, 1, 5, 16, tzinfo=UTC)
    assert any(mark.elapsed_seconds == 3600 for mark in route.time_marks)
