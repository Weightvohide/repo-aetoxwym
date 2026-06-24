import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def validate_content_type(headers):
    """Duplicated header validation across all route files."""
    content_type = headers.get("Content-Type", "")
    if "application/json" not in content_type:
        return {
            "status": "error",
            "code": 415,
            "message": "Content-Type must be application/json",
            "data": None,
        }
    return None


def parse_request_body(body):
    """Duplicated body parsing across all route files."""
    try:
        return json.loads(body), None
    except (json.JSONDecodeError, TypeError) as e:
        return None, {
            "status": "error",
            "code": 400,
            "message": f"Invalid JSON: {str(e)}",
            "data": None,
        }


def handle_get_product(request, product_service):
    product_id = request.get("path_params", {}).get("id")

    if not product_id:
        return {"status": "error", "code": 400, "message": "Product ID is required", "data": None}

    try:
        product_id = int(product_id)
    except (ValueError, TypeError):
        return {"status": "error", "code": 400, "message": "Product ID must be an integer", "data": None}

    try:
        result = product_service.get_product(product_id)
        return result
    except Exception as e:
        logger.error(f"Error getting product: {e}")
        return {"status": "error", "code": 500, "message": "Internal server error", "data": None}


def handle_create_product(request, product_service):
    # Content type validation duplicated
    error = validate_content_type(request.get("headers", {}))
    if error:
        return error

    # Body parsing duplicated
    data, error = parse_request_body(request.get("body"))
    if error:
        return error

    try:
        result = product_service.create_product(data)
        return result
    except Exception as e:
        logger.error(f"Error creating product: {e}")
        return {"status": "error", "code": 500, "message": "Internal server error", "data": None}


def handle_list_products(request, product_service):
    # Query param parsing duplicated across route files
    params = request.get("query_params", {})
    category = params.get("category")
    try:
        page = int(params.get("page", 1))
    except (ValueError, TypeError):
        page = 1
    try:
        per_page = int(params.get("per_page", 20))
    except (ValueError, TypeError):
        per_page = 20

    try:
        result = product_service.list_products(category=category, page=page, per_page=per_page)
        return result
    except Exception as e:
        logger.error(f"Error listing products: {e}")
        return {"status": "error", "code": 500, "message": "Internal server error", "data": None}
