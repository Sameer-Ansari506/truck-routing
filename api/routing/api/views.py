from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from core.container import get_services
from routing.api.serializers import (
    LocationQuerySerializer,
    TripRequestSerializer,
    present_corridor_forecast,
    present_location,
    present_trip_plan,
)

MIN_QUERY_LENGTH = 3


class HealthView(APIView):
    def get(self, request: Request) -> Response:
        return Response({"status": "ok"})


class LocationSearchView(APIView):
    def get(self, request: Request) -> Response:
        serializer = LocationQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.validated_data["query"]
        if len(query) < MIN_QUERY_LENGTH:
            return Response({"results": []})
        locations = get_services().locations.search(query)
        return Response({"results": [present_location(location) for location in locations]})


class TripPlanView(APIView):
    def post(self, request: Request) -> Response:
        serializer = TripRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = get_services().trip_planner.plan(
            serializer.to_trip_request(), serializer.validated_data["sample_interval_miles"]
        )
        return Response(present_trip_plan(plan))


class CorridorForecastView(APIView):
    def post(self, request: Request) -> Response:
        serializer = TripRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        forecast = get_services().corridor_forecasts.build(serializer.to_trip_request())
        return Response(present_corridor_forecast(forecast))
