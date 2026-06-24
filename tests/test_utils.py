import json
from datetime import datetime
from unittest.mock import patch

from src.utils.retry import with_retry
from src.utils.response import success_response, error_response, paginated_response
from src.utils.validation import validate_fields, ValidationRule
from src.utils.pagination import normalize_pagination
from src.utils.datetime_utils import format_datetime_fields
from src.utils.request_helpers import validate_content_type, parse_request_body, parse_int_param


class TestRetry:
    def test_succeeds_first_try(self):
        result = with_retry(lambda: 42)
        assert result == 42

    @patch("src.utils.retry.time.sleep")
    def test_retries_on_failure(self, mock_sleep):
        call_count = {"n": 0}

        def flaky():
            call_count["n"] += 1
            if call_count["n"] < 3:
                raise ValueError("fail")
            return "ok"

        result = with_retry(flaky, max_retries=3)
        assert result == "ok"
        assert call_count["n"] == 3

    @patch("src.utils.retry.time.sleep")
    def test_raises_after_max_retries(self, mock_sleep):
        def always_fail():
            raise RuntimeError("boom")

        try:
            with_retry(always_fail, max_retries=2)
            assert False, "Should have raised"
        except RuntimeError as e:
            assert str(e) == "boom"


class TestResponse:
    def test_success_response(self):
        resp = success_response({"id": 1}, message="Created", code=201)
        assert resp == {"status": "success", "code": 201, "message": "Created", "data": {"id": 1}}

    def test_error_response(self):
        resp = error_response("Not found", code=404)
        assert resp == {"status": "error", "code": 404, "message": "Not found", "data": None}

    def test_paginated_response(self):
        resp = paginated_response([1, 2, 3], total=10, page=1, per_page=3)
        assert resp["status"] == "success"
        assert resp["data"]["items"] == [1, 2, 3]
        assert resp["data"]["total"] == 10
        assert resp["data"]["total_pages"] == 4


class TestValidation:
    def test_required_field_missing(self):
        errors = validate_fields({}, [ValidationRule("name")])
        assert errors == ["name is required"]

    def test_wrong_type(self):
        errors = validate_fields({"age": "not_int"}, [ValidationRule("age", field_type=int)])
        assert "age must be a int" in errors[0]

    def test_min_length(self):
        errors = validate_fields({"name": "x"}, [ValidationRule("name", field_type=str, min_length=2)])
        assert "at least 2 characters" in errors[0]

    def test_min_value(self):
        errors = validate_fields({"price": -1}, [ValidationRule("price", field_type=(int, float), min_value=0)])
        assert "greater than" in errors[0]

    def test_custom_validator(self):
        rule = ValidationRule("email", field_type=str, custom=lambda v: "invalid" if "@" not in v else None)
        errors = validate_fields({"email": "bad"}, [rule])
        assert errors == ["invalid"]

    def test_valid_data(self):
        errors = validate_fields(
            {"name": "Alice", "email": "a@b.com"},
            [
                ValidationRule("name", field_type=str, min_length=2),
                ValidationRule("email", field_type=str, custom=lambda v: None if "@" in v else "bad"),
            ],
        )
        assert errors == []


class TestPagination:
    def test_normal(self):
        page, per_page, offset = normalize_pagination(2, 10)
        assert (page, per_page, offset) == (2, 10, 10)

    def test_clamps_page(self):
        page, per_page, offset = normalize_pagination(-1, 10)
        assert page == 1

    def test_clamps_per_page_min(self):
        page, per_page, offset = normalize_pagination(1, 0)
        assert per_page == 1

    def test_clamps_per_page_max(self):
        page, per_page, offset = normalize_pagination(1, 200)
        assert per_page == 100


class TestDatetimeUtils:
    def test_formats_datetime(self):
        record = {"created_at": datetime(2024, 1, 15, 10, 30, 0), "name": "test"}
        result = format_datetime_fields(record, ["created_at"])
        assert result["created_at"] == "2024-01-15T10:30:00Z"
        assert result["name"] == "test"

    def test_ignores_non_datetime(self):
        record = {"created_at": "already_string"}
        result = format_datetime_fields(record, ["created_at"])
        assert result["created_at"] == "already_string"

    def test_ignores_missing_field(self):
        record = {"name": "test"}
        result = format_datetime_fields(record, ["created_at"])
        assert "created_at" not in result


class TestRequestHelpers:
    def test_validate_content_type_valid(self):
        assert validate_content_type({"Content-Type": "application/json"}) is None

    def test_validate_content_type_invalid(self):
        result = validate_content_type({"Content-Type": "text/plain"})
        assert result["code"] == 415

    def test_parse_request_body_valid(self):
        data, error = parse_request_body('{"key": "value"}')
        assert data == {"key": "value"}
        assert error is None

    def test_parse_request_body_invalid(self):
        data, error = parse_request_body("not json")
        assert data is None
        assert error["code"] == 400
        assert error["message"] == "Invalid JSON in request body"

    def test_parse_int_param(self):
        assert parse_int_param({"page": "5"}, "page", default=1) == 5
        assert parse_int_param({"page": "abc"}, "page", default=1) == 1
        assert parse_int_param({}, "page", default=1) == 1
