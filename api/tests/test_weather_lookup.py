from datetime import UTC, datetime, timedelta, timezone

import pytest

from core.errors import OutsideForecastWindow
from routing.domain.models import HourlyForecast, forecast_hour_for

FIRST_HOUR = datetime(2027, 1, 5, 20, tzinfo=UTC)


def _forecast(hours: int = 10) -> HourlyForecast:
    values = tuple(float(i) for i in range(hours))
    return HourlyForecast(FIRST_HOUR, values, values, values, values)


def test_arrival_between_hours_reads_the_next_hour() -> None:
    assert forecast_hour_for(datetime(2027, 1, 5, 14, 20, tzinfo=UTC)) == datetime(
        2027, 1, 5, 15, tzinfo=UTC
    )


def test_arrival_on_the_hour_reads_that_hour() -> None:
    moment = datetime(2027, 1, 5, 15, tzinfo=UTC)
    assert forecast_hour_for(moment) == moment


def test_arrival_one_second_after_the_hour_reads_the_next_hour() -> None:
    moment = datetime(2027, 1, 5, 15, 0, 1, tzinfo=UTC)
    assert forecast_hour_for(moment) == datetime(2027, 1, 5, 16, tzinfo=UTC)


def test_lookup_across_midnight_moves_to_the_next_day() -> None:
    assert forecast_hour_for(datetime(2027, 1, 5, 23, 40, tzinfo=UTC)) == datetime(
        2027, 1, 6, 0, tzinfo=UTC
    )


def test_sample_reads_the_matching_index_across_midnight() -> None:
    sample = _forecast().sample_at(datetime(2027, 1, 5, 23, 40, tzinfo=UTC))
    assert sample.wind_mph == 4.0


def test_arrival_with_a_half_hour_offset_is_rounded_in_utc() -> None:
    # 01:50 at +05:30 is 20:20 UTC, so the 21:00 UTC value applies.
    arrival = datetime(2027, 1, 6, 1, 50, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    assert forecast_hour_for(arrival) == datetime(2027, 1, 5, 21, tzinfo=UTC)
    assert _forecast().sample_at(arrival).wind_mph == 1.0


def test_sample_outside_the_forecast_raises() -> None:
    with pytest.raises(OutsideForecastWindow):
        _forecast(hours=3).sample_at(FIRST_HOUR + timedelta(hours=5))
