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


class UserService:
    def __init__(self, db_connection, max_retries=3):
        self.db = db_connection
        self.max_retries = max_retries

    def get_user(self, user_id):
        result = with_retry(
            lambda: self.db.query("SELECT * FROM users WHERE id = %s", (user_id,)),
            max_retries=self.max_retries,
        )

        if not result:
            return error_response("User not found", code=404)

        user = format_datetime_fields(result[0], DATETIME_FIELDS)
        return success_response(user)

    def create_user(self, data):
        errors = validate_fields(data, [
            ValidationRule("email", field_type=str, custom=lambda v: "email must be valid" if "@" not in v else None),
            ValidationRule("name", field_type=str, min_length=2),
        ])

        if errors:
            return error_response("; ".join(errors))

        result = with_retry(
            lambda: self.db.insert("users", data),
            max_retries=self.max_retries,
        )
        return success_response(result, message="User created", code=201)

    def list_users(self, page=1, per_page=20):
        page, per_page, offset = normalize_pagination(page, per_page)

        def fetch():
            results = self.db.query("SELECT * FROM users LIMIT %s OFFSET %s", (per_page, offset))
            total = self.db.query("SELECT COUNT(*) FROM users")[0]["count"]
            return results, total

        results, total = with_retry(fetch, max_retries=self.max_retries)

        for user in results:
            format_datetime_fields(user, DATETIME_FIELDS)

        return paginated_response(results, total, page, per_page)
