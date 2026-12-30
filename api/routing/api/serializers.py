from datetime import datetime, timedelta
from typing import Any

from rest_framework import serializers

from core.container import utc_now
from core.geo import Coordinate, haversine_miles, simplify
from routing.domain.models import (
    CellForecast,
    Checkpoint,
    CorridorForecast,
    Location,
    RiskLevel,
    RoutePlan,
    TripPlan,
    TripRequest,
)
from routing.domain.sampling import SAMPLE_INTERVALS_MILES

MIN_LOAD_LB = 1
MAX_LOAD_LB = 80_000
DEPARTURE_GRACE = timedelta(minutes=5)
MIN_TRIP_MILES = 0.5
# About 30 m: invisible at the zoom levels that show a whole trip, and roughly 10x smaller.
GEOMETRY_TOLERANCE_DEGREES = 0.0003


class OffsetDateTimeField(serializers.Field):
    default_error_messages = {
        "invalid": "Enter the departure as a date and time, for example 2027-01-05T14:00:00-06:00.",
        "no_offset": "The departure time needs a time zone offset, for example -06:00.",
    }

    def to_internal_value(self, data: Any) -> datetime:
        try:
            value = datetime.fromisoformat(str(data))
        except ValueError:
            self.fail("invalid")
        if value.tzinfo is None:
            self.fail("no_offset")
        return value

    def to_representation(self, value: datetime) -> str:
        return value.isoformat()


class LocationInputSerializer(serializers.Serializer):
    label = serializers.CharField(max_length=200)
    latitude = serializers.FloatField(min_value=-90, max_value=90)
    longitude = serializers.FloatField(min_value=-180, max_value=180)


class TripRequestSerializer(serializers.Serializer):
    origin = LocationInputSerializer()
    destination = LocationInputSerializer()
    departure_time = OffsetDateTimeField()
    load_weight_lb = serializers.IntegerField(
        min_value=MIN_LOAD_LB,
        max_value=MAX_LOAD_LB,
        error_messages={
            "min_value": "Load weight must be between 1 and 80,000 lb.",
            "max_value": "Load weight must be between 1 and 80,000 lb.",
            "invalid": "Load weight must be a whole number of pounds.",
        },
    )
    sample_interval_miles = serializers.ChoiceField(
        choices=SAMPLE_INTERVALS_MILES,
        default=25,
        error_messages={"invalid_choice": "Checkpoint spacing must be 10, 25 or 50 miles."},
    )

    def validate_departure_time(self, value: datetime) -> datetime:
        if value < utc_now() - DEPARTURE_GRACE:
            raise serializers.ValidationError("The departure time is in the past.")
        return value

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        origin = _coordinate(attrs["origin"])
        destination = _coordinate(attrs["destination"])
        if haversine_miles(origin, destination) < MIN_TRIP_MILES:
            raise serializers.ValidationError(
                {"destination": "Origin and destination must be different places."}
            )
        return attrs

    def to_trip_request(self) -> TripRequest:
        data = self.validated_data
        return TripRequest(
            origin=Location(data["origin"]["label"], _coordinate(data["origin"])),
            destination=Location(data["destination"]["label"], _coordinate(data["destination"])),
            departure=data["departure_time"],
            load_weight_lb=data["load_weight_lb"],
        )


class LocationQuerySerializer(serializers.Serializer):
    query = serializers.CharField(max_length=100, trim_whitespace=True)


def _coordinate(location: dict[str, Any]) -> Coordinate:
    return Coordinate(location["latitude"], location["longitude"])


def present_location(location: Location) -> dict[str, Any]:
    return {
        "label": location.label,
        "latitude": location.coordinate.latitude,
        "longitude": location.coordinate.longitude,
    }


def _present_checkpoint(index: int, checkpoint: Checkpoint) -> dict[str, Any]:
    position, weather = checkpoint.position, checkpoint.weather
    return {
        "index": index,
        "latitude": round(position.coordinate.latitude, 5),
        "longitude": round(position.coordinate.longitude, 5),
        "miles_from_origin": round(position.miles_from_origin, 1),
        "eta": position.eta.isoformat(timespec="seconds"),
        "wind_mph": round(weather.wind_mph, 1),
        "gust_mph": round(weather.gust_mph, 1),
        "rain_in_per_hr": round(weather.rain_in_per_hr, 3),
        "snow_in_per_hr": round(weather.snow_in_per_hr, 3),
        "level": checkpoint.level.key,
    }


def _present_route(plan: RoutePlan, recommended_name: str) -> dict[str, Any]:
    route, summary = plan.route, plan.summary
    return {
        "name": route.name,
        "is_recommended": route.name == recommended_name,
        "distance_miles": round(route.distance_miles, 1),
        "travel_time_seconds": route.travel_time_seconds,
        "departure_time": route.departure.isoformat(timespec="seconds"),
        "arrival_time": route.arrival.isoformat(timespec="seconds"),
        "average_risk": round(summary.average_risk, 2),
        "average_level": RiskLevel(round(summary.average_risk)).key,
        "miles_by_level": {level.key: round(summary.miles_at(level), 1) for level in RiskLevel},
        "geometry": [
            [round(point.longitude, 5), round(point.latitude, 5)]
            for point in simplify(route.points, GEOMETRY_TOLERANCE_DEGREES)
        ],
        "checkpoints": [
            _present_checkpoint(index, checkpoint)
            for index, checkpoint in enumerate(plan.checkpoints)
        ],
    }


def present_trip_plan(plan: TripPlan) -> dict[str, Any]:
    recommendation = plan.recommendation
    return {
        "routes": [_present_route(route, recommendation.route_name) for route in plan.routes],
        "recommendation": {
            "route_name": recommendation.route_name,
            "reason": recommendation.reason,
            "deciding_factor": recommendation.deciding_factor,
            "is_safe": recommendation.is_safe,
        },
        "notice": plan.notice,
    }


def _present_cell(forecast: CellForecast) -> dict[str, Any]:
    cell = forecast.cell
    return {
        "id": cell.cell_id,
        "bounds": [round(v, 4) for v in (cell.west, cell.south, cell.east, cell.north)],
        "wind_mph": [round(v, 1) for v in forecast.wind_mph],
        "rain_in_per_hr": [round(v, 2) for v in forecast.rain_in_per_hr],
        "snow_in_per_hr": [round(v, 2) for v in forecast.snow_in_per_hr],
        "levels": [int(level) for level in forecast.levels],
    }


def present_corridor_forecast(forecast: CorridorForecast) -> dict[str, Any]:
    return {
        "hours": [hour.isoformat(timespec="seconds") for hour in forecast.hours],
        "cells": [_present_cell(cell) for cell in forecast.cells],
    }
