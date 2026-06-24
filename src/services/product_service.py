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

DATETIME_FIELDS = ["created_at", "updated_at"]


class ProductService:
    def __init__(self, db_connection, max_retries=3):
        self.db = db_connection
        self.max_retries = max_retries

    def get_product(self, product_id):
        result = with_retry(
            lambda: self.db.query("SELECT * FROM products WHERE id = %s", (product_id,)),
            max_retries=self.max_retries,
        )

        if not result:
            return error_response("Product not found", code=404)

        product = format_datetime_fields(result[0], DATETIME_FIELDS)
        return success_response(product)

    def create_product(self, data):
        errors = validate_fields(data, [
            ValidationRule("name", field_type=str, min_length=2),
            ValidationRule("price", field_type=(int, float), min_value=0),
            ValidationRule("category", field_type=str, min_length=2),
        ])

        if errors:
            return error_response("; ".join(errors))

        result = with_retry(
            lambda: self.db.insert("products", data),
            max_retries=self.max_retries,
        )
        return success_response(result, message="Product created", code=201)

    def list_products(self, category=None, page=1, per_page=20):
        page, per_page, offset = normalize_pagination(page, per_page)

        params = []
        count_params = []
        query = "SELECT * FROM products"
        count_query = "SELECT COUNT(*) FROM products"
        if category:
            query += " WHERE category = %s"
            count_query += " WHERE category = %s"
            params.append(category)
            count_params.append(category)
        query += " LIMIT %s OFFSET %s"
        params.extend([per_page, offset])

        def fetch():
            results = self.db.query(query, tuple(params))
            total = self.db.query(count_query, tuple(count_params))[0]["count"]
            return results, total

        results, total = with_retry(fetch, max_retries=self.max_retries)

        for product in results:
            format_datetime_fields(product, DATETIME_FIELDS)

        return paginated_response(results, total, page, per_page)
