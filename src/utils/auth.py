import logging
import os
from functools import wraps
from typing import Callable, Optional

from src.utils.response import error_response

logger = logging.getLogger(__name__)

API_KEY_HEADER = "X-API-Key"
API_KEY_ENV_VAR = "APP_API_KEY"


def get_api_key() -> Optional[str]:
    """Retrieve the expected API key from the environment."""
    return os.environ.get(API_KEY_ENV_VAR)


def authenticate_request(request: dict) -> Optional[dict]:
    """Validate the API key in the request headers.

    Returns an error response dict if authentication fails, None if valid.
    """
    expected_key = get_api_key()
    if not expected_key:
        logger.warning("No API key configured; authentication is disabled")
        return None

    headers = request.get("headers", {})
    provided_key = headers.get(API_KEY_HEADER)

    if not provided_key:
        return error_response("Authentication required", code=401)

    if provided_key != expected_key:
        return error_response("Invalid API key", code=403)

    return None


def require_auth(handler: Callable) -> Callable:
    """Decorator that enforces API key authentication before calling the handler."""
    @wraps(handler)
    def wrapper(request, *args, **kwargs):
        auth_error = authenticate_request(request)
        if auth_error:
            return auth_error
        return handler(request, *args, **kwargs)
    return wrapper
