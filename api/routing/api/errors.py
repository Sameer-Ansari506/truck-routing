import logging
from typing import Any

from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.response import Response

from core.errors import AppError

logger = logging.getLogger(__name__)

GENERIC_MESSAGE = "Something went wrong on our side. Please try again."


def _error_response(code: str, message: str, http_status: int, **extra: Any) -> Response:
    return Response({"error": {"code": code, "message": message, **extra}}, status=http_status)


def _flatten(detail: Any, prefix: str = "") -> dict[str, str]:
    if isinstance(detail, dict):
        flat: dict[str, str] = {}
        for key, value in detail.items():
            name = prefix if key == "non_field_errors" else f"{prefix}.{key}".strip(".")
            flat.update(_flatten(value, name))
        return flat
    if isinstance(detail, list) and detail:
        return _flatten(detail[0], prefix)
    return {prefix or "request": str(detail)}


def handle_exception(exc: Exception, context: dict[str, Any]) -> Response:
    """Every error leaves the API as {"error": {"code", "message"}}."""
    if isinstance(exc, AppError):
        return _error_response(exc.code, exc.message, exc.status_code)
    if isinstance(exc, ValidationError):
        fields = _flatten(exc.detail)
        return _error_response(
            "invalid_request",
            next(iter(fields.values()), "The request is not valid."),
            status.HTTP_400_BAD_REQUEST,
            fields=fields,
        )
    if isinstance(exc, APIException):
        return _error_response(exc.default_code, str(exc.detail), exc.status_code)
    logger.exception("Unhandled error", exc_info=exc)
    return _error_response("internal_error", GENERIC_MESSAGE, status.HTTP_500_INTERNAL_SERVER_ERROR)
