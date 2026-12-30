import pytest

from routing.domain.models import RiskLevel, WeatherSample
from routing.domain.risk import (
    assess_risk,
    rain_level,
    snow_level,
    wind_level,
    wind_level_for_load,
)

L, M, H, S, N = (
    RiskLevel.LOW,
    RiskLevel.MODERATE,
    RiskLevel.HIGH,
    RiskLevel.SEVERE,
    RiskLevel.NO_TRAVEL,
)


@pytest.mark.parametrize(
    ("wind", "expected"),
    [
        (0, L),
        (24.9, L),
        (25, M),
        (34, M),
        (34.6, M),
        (34.99, M),
        (35, H),
        (44, H),
        (44.9, H),
        (45, S),
        (54, S),
        (54.9, S),
        (55, N),
        (80, N),
    ],
)
def test_wind_bands_are_continuous(wind: float, expected: RiskLevel) -> None:
    assert wind_level(wind) == expected


@pytest.mark.parametrize(
    ("rain", "expected"),
    [
        (0, L),
        (0.09, L),
        (0.0999, L),
        (0.10, M),
        (0.24, M),
        (0.25, H),
        (0.49, H),
        (0.50, S),
        (0.99, S),
        (1.00, S),
        (1.01, N),
    ],
)
def test_rain_shared_edges_go_to_the_higher_level_except_the_last(
    rain: float, expected: RiskLevel
) -> None:
    assert rain_level(rain) == expected


@pytest.mark.parametrize(
    ("snow", "expected"),
    [
        (0, L),
        (0.49, L),
        (0.5, M),
        (0.99, M),
        (1.0, H),
        (1.99, H),
        (2.0, S),
        (2.99, S),
        (3.0, S),
        (3.01, N),
    ],
)
def test_snow_shared_edges_go_to_the_higher_level_except_the_last(
    snow: float, expected: RiskLevel
) -> None:
    assert snow_level(snow) == expected


@pytest.mark.parametrize(
    ("wind", "load", "expected"),
    [
        (55, 1, N),
        (60, 80_000, N),
        (54.9, 1, S),
        (45, 29_999, S),
        (45, 30_000, S),
        (45, 30_001, N),
        (54.9, 30_001, N),
        (44.9, 30_001, H),
        (35, 39_999, H),
        (35, 40_000, H),
        (35, 40_001, S),
        (44.9, 40_001, S),
        (34.9, 40_001, M),
        (45, 40_001, N),
    ],
)
def test_load_rules_at_and_around_their_limits(wind: float, load: int, expected: RiskLevel) -> None:
    assert wind_level_for_load(wind, load) == expected


def test_checkpoint_level_is_the_worst_condition_after_load_rules() -> None:
    weather = WeatherSample(wind_mph=36, gust_mph=60, rain_in_per_hr=0.12, snow_in_per_hr=0.0)
    assert assess_risk(weather, 30_000) == H
    assert assess_risk(weather, 42_000) == S


def test_rain_or_snow_can_outrank_wind() -> None:
    weather = WeatherSample(wind_mph=10, gust_mph=15, rain_in_per_hr=0.0, snow_in_per_hr=3.5)
    assert assess_risk(weather, 10_000) == N


def test_gusts_do_not_change_the_level() -> None:
    weather = WeatherSample(wind_mph=10, gust_mph=70, rain_in_per_hr=0.0, snow_in_per_hr=0.0)
    assert assess_risk(weather, 42_000) == L
