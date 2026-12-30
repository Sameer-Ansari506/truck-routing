from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from rest_framework.test import APIClient

from core.container import Services, utc_now
from routing.services.build_corridor_forecast import CorridorForecastBuilder
from routing.services.plan_trip import TripPlanner
from routing.services.route_options import RouteOptionsFinder
from tests.fakes import FakeLocationRepository, FakeRouteRepository, FakeWeatherRepository


def _install_fakes(monkeypatch: pytest.MonkeyPatch, wind_mph: float = 5.0) -> FakeRouteRepository:
    routes = FakeRouteRepository()
    weather = FakeWeatherRepository(wind_mph)
    options = RouteOptionsFinder(routes)
    services = Services(
        trip_planner=TripPlanner(options, weather, utc_now),
        corridor_forecasts=CorridorForecastBuilder(options, weather, utc_now),
        locations=FakeLocationRepository(),
    )
    monkeypatch.setattr("routing.api.views.get_services", lambda: services)
    return routes


def _body(**overrides: Any) -> dict[str, Any]:
    departure = (datetime.now(UTC) + timedelta(hours=1)).replace(microsecond=0)
    return {
        "origin": {"label": "Kansas City, MO", "latitude": 39.1, "longitude": -94.58},
        "destination": {"label": "Denver, CO", "latitude": 39.74, "longitude": -104.99},
        "departureTime": departure.isoformat(),
        "loadWeightLb": 42_000,
        "sampleIntervalMiles": 25,
        **overrides,
    }


def _post(path: str, body: dict[str, Any]) -> Any:
    return APIClient().post(f"/api/v1/{path}", body, format="json")


def test_trip_plan_returns_three_routes_with_checkpoints_and_a_recommendation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _install_fakes(monkeypatch)
    response = _post("trip-plans", _body())
    assert response.status_code == 200
    data = response.json()
    assert [route["name"] for route in data["routes"]] == ["Route A", "Route B", "Route C"]
    first = data["routes"][0]
    assert first["checkpoints"][0]["milesFromOrigin"] == 0
    assert first["checkpoints"][-1]["milesFromOrigin"] == first["distanceMiles"]
    assert sum(first["milesByLevel"].values()) == pytest.approx(first["distanceMiles"], abs=0.2)
    assert set(first["milesByLevel"]) == {"low", "moderate", "high", "severe", "noTravel"}
    assert data["recommendation"]["routeName"] == "Route A"
    assert data["recommendation"]["decidingFactor"] == "travelTime"
    assert data["recommendation"]["isSafe"] is True
    assert data["notice"] is None
    assert sum(route["isRecommended"] for route in data["routes"]) == 1


def test_heavier_load_raises_the_risk_in_strong_wind(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fakes(monkeypatch, wind_mph=36)
    light = _post("trip-plans", _body(loadWeightLb=30_000)).json()
    heavy = _post("trip-plans", _body(loadWeightLb=42_000)).json()
    assert {c["level"] for c in light["routes"][0]["checkpoints"]} == {"high"}
    assert {c["level"] for c in heavy["routes"][0]["checkpoints"]} == {"severe"}


def test_corridor_forecast_returns_49_hours_per_cell(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fakes(monkeypatch)
    response = _post("corridor-forecast", _body())
    assert response.status_code == 200
    data = response.json()
    assert len(data["hours"]) == 49
    assert 0 < len(data["cells"]) <= 250
    assert all(len(cell["levels"]) == 49 for cell in data["cells"])


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"loadWeightLb": 0}, "loadWeightLb"),
        ({"loadWeightLb": 80_001}, "loadWeightLb"),
        ({"sampleIntervalMiles": 15}, "sampleIntervalMiles"),
        ({"departureTime": "2020-01-01T10:00:00+00:00"}, "departureTime"),
        ({"departureTime": "2030-01-01T10:00:00"}, "departureTime"),
        (
            {"destination": {"label": "Same", "latitude": 39.1, "longitude": -94.58}},
            "destination",
        ),
    ],
)
def test_invalid_requests_get_one_error_shape(
    monkeypatch: pytest.MonkeyPatch, overrides: dict[str, Any], field: str
) -> None:
    _install_fakes(monkeypatch)
    response = _post("trip-plans", _body(**overrides))
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "invalid_request"
    assert field in error["fields"]
    assert error["message"]


def test_departure_too_far_ahead_is_outside_the_forecast(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fakes(monkeypatch)
    far = (datetime.now(UTC) + timedelta(days=20)).isoformat()
    response = _post("trip-plans", _body(departureTime=far))
    assert response.status_code == 422
    assert "16-day" in response.json()["error"]["message"]


def test_changing_the_interval_reuses_routes_only_through_the_repository(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    routes = _install_fakes(monkeypatch)
    _post("trip-plans", _body(sampleIntervalMiles=10))
    _post("trip-plans", _body(sampleIntervalMiles=50))
    assert len({query.cache_key() for query in routes.queries}) == 1


def test_location_search(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fakes(monkeypatch)
    assert APIClient().get("/api/v1/locations", {"query": "De"}).json() == {"results": []}
    results = APIClient().get("/api/v1/locations", {"query": "Denver"}).json()["results"]
    assert results[0]["label"] == "Denver, CO"


def test_health() -> None:
    assert APIClient().get("/api/v1/health").json() == {"status": "ok"}
