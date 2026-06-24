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
def handle_get_product(request, product_service):
    product_id = request.get("path_params", {}).get("id")

    if not product_id:
        return error_response("Product ID is required")

    try:
        product_id = int(product_id)
    except (ValueError, TypeError):
        return error_response("Product ID must be an integer")

    try:
        return product_service.get_product(product_id)
    except Exception as e:
        logger.error(f"Error getting product: {e}")
        return error_response("Internal server error", code=500)


@require_auth
def handle_create_product(request, product_service):
    error = validate_content_type(request.get("headers", {}))
    if error:
        return error

    data, error = parse_request_body(request.get("body"))
    if error:
        return error

    try:
        return product_service.create_product(data)
    except Exception as e:
        logger.error(f"Error creating product: {e}")
        return error_response("Internal server error", code=500)


@require_auth
def handle_list_products(request, product_service):
    params = request.get("query_params", {})
    category = params.get("category")
    page = parse_int_param(params, "page", default=1)
    per_page = parse_int_param(params, "per_page", default=20)

    try:
        return product_service.list_products(category=category, page=page, per_page=per_page)
    except Exception as e:
        logger.error(f"Error listing products: {e}")
        return error_response("Internal server error", code=500)
