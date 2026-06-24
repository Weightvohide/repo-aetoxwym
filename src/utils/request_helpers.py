import json
from typing import Any, Optional

from src.utils.response import error_response


def validate_content_type(headers: dict) -> Optional[dict]:
    """Validate that the Content-Type header is application/json.

    Returns an error response dict if invalid, None if valid.
    """
    content_type = headers.get("Content-Type", "")
    if "application/json" not in content_type:
        return error_response("Content-Type must be application/json", code=415)
    return None


def parse_request_body(body: Any) -> tuple[Optional[dict], Optional[dict]]:
    """Parse a JSON request body.

    Returns:
        Tuple of (parsed_data, error_response). One will always be None.
    """
    try:
        return json.loads(body), None
    except (json.JSONDecodeError, TypeError):
        return None, error_response("Invalid JSON in request body", code=400)


def parse_int_param(params: dict, key: str, default: int = 0) -> int:
    """Safely parse an integer query parameter with a default fallback."""
    try:
        return int(params.get(key, default))
    except (ValueError, TypeError):
        return default
