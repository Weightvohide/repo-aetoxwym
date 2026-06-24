import json
import time
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, db_connection, max_retries=3):
        self.db = db_connection
        self.max_retries = max_retries

    def get_user(self, user_id):
        # Retry logic duplicated across services
        retries = 0
        while retries < self.max_retries:
            try:
                result = self.db.query(f"SELECT * FROM users WHERE id = {user_id}")
                break
            except Exception as e:
                retries += 1
                if retries >= self.max_retries:
                    logger.error(f"Failed after {self.max_retries} retries: {e}")
                    raise
                wait_time = 2 ** retries
                logger.warning(f"Retry {retries}/{self.max_retries}, waiting {wait_time}s")
                time.sleep(wait_time)

        if not result:
            return {"status": "error", "code": 404, "message": "User not found", "data": None}

        # Date formatting duplicated across services
        user = result[0]
        if user.get("created_at"):
            dt = user["created_at"]
            if isinstance(dt, datetime):
                user["created_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        if user.get("updated_at"):
            dt = user["updated_at"]
            if isinstance(dt, datetime):
                user["updated_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        return {"status": "success", "code": 200, "message": "OK", "data": user}

    def create_user(self, data):
        # Validation logic duplicated across services
        errors = []
        if not data.get("email"):
            errors.append("email is required")
        elif not isinstance(data["email"], str):
            errors.append("email must be a string")
        elif "@" not in data["email"]:
            errors.append("email must be valid")

        if not data.get("name"):
            errors.append("name is required")
        elif not isinstance(data["name"], str):
            errors.append("name must be a string")
        elif len(data["name"]) < 2:
            errors.append("name must be at least 2 characters")

        if errors:
            return {"status": "error", "code": 400, "message": "; ".join(errors), "data": None}

        # Retry logic duplicated
        retries = 0
        while retries < self.max_retries:
            try:
                result = self.db.insert("users", data)
                break
            except Exception as e:
                retries += 1
                if retries >= self.max_retries:
                    logger.error(f"Failed after {self.max_retries} retries: {e}")
                    raise
                wait_time = 2 ** retries
                logger.warning(f"Retry {retries}/{self.max_retries}, waiting {wait_time}s")
                time.sleep(wait_time)

        return {"status": "success", "code": 201, "message": "User created", "data": result}

    def list_users(self, page=1, per_page=20):
        # Pagination logic duplicated across services
        if page < 1:
            page = 1
        if per_page < 1:
            per_page = 1
        if per_page > 100:
            per_page = 100
        offset = (page - 1) * per_page

        # Retry logic duplicated
        retries = 0
        while retries < self.max_retries:
            try:
                results = self.db.query(
                    f"SELECT * FROM users LIMIT {per_page} OFFSET {offset}"
                )
                total = self.db.query("SELECT COUNT(*) FROM users")[0]["count"]
                break
            except Exception as e:
                retries += 1
                if retries >= self.max_retries:
                    logger.error(f"Failed after {self.max_retries} retries: {e}")
                    raise
                wait_time = 2 ** retries
                logger.warning(f"Retry {retries}/{self.max_retries}, waiting {wait_time}s")
                time.sleep(wait_time)

        # Date formatting duplicated
        for user in results:
            if user.get("created_at"):
                dt = user["created_at"]
                if isinstance(dt, datetime):
                    user["created_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            if user.get("updated_at"):
                dt = user["updated_at"]
                if isinstance(dt, datetime):
                    user["updated_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        return {
            "status": "success",
            "code": 200,
            "message": "OK",
            "data": {
                "items": results,
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (total + per_page - 1) // per_page,
            },
        }
