from typing import Any, Optional


def success_response(data: Any, message: str = "OK", code: int = 200) -> dict:
    """Build a standardized success response."""
    return {"status": "success", "code": code, "message": message, "data": data}


def error_response(message: str, code: int = 400) -> dict:
    """Build a standardized error response."""
    return {"status": "error", "code": code, "message": message, "data": None}


def paginated_response(
    items: list,
    total: int,
    page: int,
    per_page: int,
) -> dict:
    """Build a standardized paginated success response."""
    total_pages = (total + per_page - 1) // per_page
    return success_response(
        data={
            "items": items,
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
        }
    )
