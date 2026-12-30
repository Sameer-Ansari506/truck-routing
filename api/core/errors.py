class AppError(Exception):
    """An error with a message that is safe to show to a driver."""

    status_code = 500
    code = "internal_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidTripRequest(AppError):
    status_code = 400
    code = "invalid_request"


class NoRouteFound(AppError):
    status_code = 422
    code = "no_route_found"


class OutsideForecastWindow(AppError):
    status_code = 422
    code = "outside_forecast_window"


class ProviderTimeout(AppError):
    status_code = 504
    code = "provider_timeout"


class ProviderRateLimited(AppError):
    status_code = 503
    code = "provider_rate_limited"


class ProviderUnavailable(AppError):
    status_code = 502
    code = "provider_unavailable"
