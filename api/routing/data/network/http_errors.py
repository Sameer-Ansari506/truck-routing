import logging
from collections.abc import Callable

import httpx

from core.errors import AppError, ProviderRateLimited, ProviderTimeout, ProviderUnavailable

logger = logging.getLogger(__name__)


def send_request(provider: str, request: Callable[[], httpx.Response]) -> httpx.Response:
    """Run a request and turn transport failures into errors a driver can read."""
    try:
        response = request()
    except httpx.TimeoutException as error:
        raise ProviderTimeout(
            f"The {provider} service took too long to answer. Please try again."
        ) from error
    except httpx.RequestError as error:
        logger.warning("%s request failed: %s", provider, error)
        raise ProviderUnavailable(
            f"The {provider} service could not be reached. Please try again."
        ) from error
    if response.status_code == 429:
        logger.warning("%s rate limited: %s", provider, response.text[:300])
        raise ProviderRateLimited(
            f"The {provider} service is busy right now. Please wait a minute and try again."
        )
    return response


def unavailable_error(provider: str, response: httpx.Response) -> AppError:
    logger.error("%s returned %s: %s", provider, response.status_code, response.text[:500])
    return ProviderUnavailable(f"The {provider} service is unavailable. Please try again later.")
