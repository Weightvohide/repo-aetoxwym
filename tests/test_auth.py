import os
from unittest.mock import patch

from src.utils.auth import authenticate_request, require_auth


class TestAuthenticateRequest:
    def test_no_api_key_configured_allows_request(self):
        with patch.dict(os.environ, {}, clear=True):
            result = authenticate_request({"headers": {}})
        assert result is None

    def test_missing_api_key_header_returns_401(self):
        with patch.dict(os.environ, {"APP_API_KEY": "secret-key"}):
            result = authenticate_request({"headers": {}})
        assert result["code"] == 401

    def test_wrong_api_key_returns_403(self):
        with patch.dict(os.environ, {"APP_API_KEY": "secret-key"}):
            result = authenticate_request({"headers": {"X-API-Key": "wrong"}})
        assert result["code"] == 403

    def test_correct_api_key_allows_request(self):
        with patch.dict(os.environ, {"APP_API_KEY": "secret-key"}):
            result = authenticate_request({"headers": {"X-API-Key": "secret-key"}})
        assert result is None


class TestRequireAuth:
    def test_decorator_blocks_unauthenticated(self):
        @require_auth
        def handler(request, svc):
            return {"status": "success"}

        with patch.dict(os.environ, {"APP_API_KEY": "key123"}):
            result = handler({"headers": {}}, None)
        assert result["code"] == 401

    def test_decorator_passes_authenticated(self):
        @require_auth
        def handler(request, svc):
            return {"status": "success"}

        with patch.dict(os.environ, {"APP_API_KEY": "key123"}):
            result = handler({"headers": {"X-API-Key": "key123"}}, None)
        assert result["status"] == "success"
