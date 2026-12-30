from collections.abc import Sequence
from datetime import datetime
from typing import Any

import httpx

from core.geo import Coordinate
from routing.data.network.http_errors import send_request, unavailable_error

WEATHER = "weather"
HOURLY_VARIABLES = ("wind_speed_10m", "wind_gusts_10m", "rain", "showers", "snowfall")


class OpenMeteoClient:
    url = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, http: httpx.Client) -> None:
        self._http = http

    def hourly_forecasts(
        self, coordinates: Sequence[Coordinate], first_hour: datetime, last_hour: datetime
    ) -> list[dict[str, Any]]:
        params = {
            "latitude": ",".join(f"{point.latitude:.4f}" for point in coordinates),
            "longitude": ",".join(f"{point.longitude:.4f}" for point in coordinates),
            "hourly": ",".join(HOURLY_VARIABLES),
            "wind_speed_unit": "mph",
            "precipitation_unit": "inch",
            "timezone": "GMT",
            "timeformat": "unixtime",
            "start_hour": first_hour.strftime("%Y-%m-%dT%H:%M"),
            "end_hour": last_hour.strftime("%Y-%m-%dT%H:%M"),
        }
        response = send_request(WEATHER, lambda: self._http.get(self.url, params=params))
        if response.status_code != 200:
            raise unavailable_error(WEATHER, response)
        payload = response.json()
        return payload if isinstance(payload, list) else [payload]
