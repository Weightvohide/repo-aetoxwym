import logging

from src.utils import (
    with_retry,
    success_response,
    error_response,
    paginated_response,
    validate_fields,
    ValidationRule,
    normalize_pagination,
    format_datetime_fields,
)

logger = logging.getLogger(__name__)

DATETIME_FIELDS = ["created_at", "updated_at", "shipped_at"]


class OrderService:
    def __init__(self, db_connection, max_retries=3):
        self.db = db_connection
        self.max_retries = max_retries

    def get_order(self, order_id):
        result = with_retry(
            lambda: self.db.query("SELECT * FROM orders WHERE id = %s", (order_id,)),
            max_retries=self.max_retries,
        )

        if not result:
            return error_response("Order not found", code=404)

        order = format_datetime_fields(result[0], DATETIME_FIELDS)
        return success_response(order)

    def create_order(self, data):
        errors = validate_fields(data, [
            ValidationRule("user_id", field_type=int),
            ValidationRule("items", field_type=list, min_length=1),
            ValidationRule("shipping_address", field_type=str, min_length=10),
        ])

        if errors:
            return error_response("; ".join(errors))

        result = with_retry(
            lambda: self.db.insert("orders", data),
            max_retries=self.max_retries,
        )
        return success_response(result, message="Order created", code=201)

    def list_orders(self, user_id, page=1, per_page=20):
        page, per_page, offset = normalize_pagination(page, per_page)

        def fetch():
            results = self.db.query(
                "SELECT * FROM orders WHERE user_id = %s LIMIT %s OFFSET %s", (user_id, per_page, offset)
            )
            total = self.db.query(
                "SELECT COUNT(*) FROM orders WHERE user_id = %s", (user_id,)
            )[0]["count"]
            return results, total

        results, total = with_retry(fetch, max_retries=self.max_retries)

        for order in results:
            format_datetime_fields(order, DATETIME_FIELDS)

        return paginated_response(results, total, page, per_page)
