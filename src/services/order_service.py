import json
import time
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class OrderService:
    def __init__(self, db_connection, max_retries=3):
        self.db = db_connection
        self.max_retries = max_retries

    def get_order(self, order_id):
        # Retry logic duplicated from user_service
        retries = 0
        while retries < self.max_retries:
            try:
                result = self.db.query(f"SELECT * FROM orders WHERE id = {order_id}")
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
            return {"status": "error", "code": 404, "message": "Order not found", "data": None}

        # Date formatting duplicated from user_service
        order = result[0]
        if order.get("created_at"):
            dt = order["created_at"]
            if isinstance(dt, datetime):
                order["created_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        if order.get("updated_at"):
            dt = order["updated_at"]
            if isinstance(dt, datetime):
                order["updated_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        if order.get("shipped_at"):
            dt = order["shipped_at"]
            if isinstance(dt, datetime):
                order["shipped_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        return {"status": "success", "code": 200, "message": "OK", "data": order}

    def create_order(self, data):
        # Validation logic duplicated from user_service
        errors = []
        if not data.get("user_id"):
            errors.append("user_id is required")
        elif not isinstance(data["user_id"], int):
            errors.append("user_id must be an integer")

        if not data.get("items"):
            errors.append("items is required")
        elif not isinstance(data["items"], list):
            errors.append("items must be a list")
        elif len(data["items"]) < 1:
            errors.append("items must have at least 1 item")

        if not data.get("shipping_address"):
            errors.append("shipping_address is required")
        elif not isinstance(data["shipping_address"], str):
            errors.append("shipping_address must be a string")
        elif len(data["shipping_address"]) < 10:
            errors.append("shipping_address must be at least 10 characters")

        if errors:
            return {"status": "error", "code": 400, "message": "; ".join(errors), "data": None}

        # Retry logic duplicated
        retries = 0
        while retries < self.max_retries:
            try:
                result = self.db.insert("orders", data)
                break
            except Exception as e:
                retries += 1
                if retries >= self.max_retries:
                    logger.error(f"Failed after {self.max_retries} retries: {e}")
                    raise
                wait_time = 2 ** retries
                logger.warning(f"Retry {retries}/{self.max_retries}, waiting {wait_time}s")
                time.sleep(wait_time)

        return {"status": "success", "code": 201, "message": "Order created", "data": result}

    def list_orders(self, user_id, page=1, per_page=20):
        # Pagination logic duplicated from user_service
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
                    f"SELECT * FROM orders WHERE user_id = {user_id} LIMIT {per_page} OFFSET {offset}"
                )
                total = self.db.query(
                    f"SELECT COUNT(*) FROM orders WHERE user_id = {user_id}"
                )[0]["count"]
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
        for order in results:
            if order.get("created_at"):
                dt = order["created_at"]
                if isinstance(dt, datetime):
                    order["created_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            if order.get("updated_at"):
                dt = order["updated_at"]
                if isinstance(dt, datetime):
                    order["updated_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            if order.get("shipped_at"):
                dt = order["shipped_at"]
                if isinstance(dt, datetime):
                    order["shipped_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")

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
