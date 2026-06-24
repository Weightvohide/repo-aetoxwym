import logging

from src.utils import (
    validate_content_type,
    parse_request_body,
    parse_int_param,
    error_response,
    require_auth,
)

logger = logging.getLogger(__name__)


@require_auth
def handle_get_user(request, user_service):
    user_id = request.get("path_params", {}).get("id")

    if not user_id:
        return error_response("User ID is required")

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return error_response("User ID must be an integer")

    try:
        return user_service.get_user(user_id)
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        return error_response("Internal server error", code=500)


@require_auth
def handle_create_user(request, user_service):
    error = validate_content_type(request.get("headers", {}))
    if error:
        return error

    data, error = parse_request_body(request.get("body"))
    if error:
        return error

    try:
        return user_service.create_user(data)
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        return error_response("Internal server error", code=500)


@require_auth
def handle_list_users(request, user_service):
    params = request.get("query_params", {})
    page = parse_int_param(params, "page", default=1)
    per_page = parse_int_param(params, "per_page", default=20)

    try:
        return user_service.list_users(page=page, per_page=per_page)
    except Exception as e:
        logger.error(f"Error listing users: {e}")
        return error_response("Internal server error", code=500)
