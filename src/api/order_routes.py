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
def handle_get_order(request, order_service):
    order_id = request.get("path_params", {}).get("id")

    if not order_id:
        return error_response("Order ID is required")

    try:
        order_id = int(order_id)
    except (ValueError, TypeError):
        return error_response("Order ID must be an integer")

    try:
        return order_service.get_order(order_id)
    except Exception as e:
        logger.error(f"Error getting order: {e}")
        return error_response("Internal server error", code=500)


@require_auth
def handle_create_order(request, order_service):
    error = validate_content_type(request.get("headers", {}))
    if error:
        return error

    data, error = parse_request_body(request.get("body"))
    if error:
        return error

    try:
        return order_service.create_order(data)
    except Exception as e:
        logger.error(f"Error creating order: {e}")
        return error_response("Internal server error", code=500)


@require_auth
def handle_list_orders(request, order_service):
    params = request.get("query_params", {})

    user_id = params.get("user_id")
    if not user_id:
        return error_response("user_id is required")
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return error_response("user_id must be an integer")

    page = parse_int_param(params, "page", default=1)
    per_page = parse_int_param(params, "per_page", default=20)

    try:
        return order_service.list_orders(user_id, page=page, per_page=per_page)
    except Exception as e:
        logger.error(f"Error listing orders: {e}")
        return error_response("Internal server error", code=500)
