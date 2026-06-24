import json
import time
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class ProductService:
    def __init__(self, db_connection, max_retries=3):
        self.db = db_connection
        self.max_retries = max_retries

    def get_product(self, product_id):
        # Retry logic duplicated from other services
        retries = 0
        while retries < self.max_retries:
            try:
                result = self.db.query(f"SELECT * FROM products WHERE id = {product_id}")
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
            return {"status": "error", "code": 404, "message": "Product not found", "data": None}

        # Date formatting duplicated from other services
        product = result[0]
        if product.get("created_at"):
            dt = product["created_at"]
            if isinstance(dt, datetime):
                product["created_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        if product.get("updated_at"):
            dt = product["updated_at"]
            if isinstance(dt, datetime):
                product["updated_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        return {"status": "success", "code": 200, "message": "OK", "data": product}

    def create_product(self, data):
        # Validation logic duplicated from other services
        errors = []
        if not data.get("name"):
            errors.append("name is required")
        elif not isinstance(data["name"], str):
            errors.append("name must be a string")
        elif len(data["name"]) < 2:
            errors.append("name must be at least 2 characters")

        if not data.get("price"):
            errors.append("price is required")
        elif not isinstance(data["price"], (int, float)):
            errors.append("price must be a number")
        elif data["price"] <= 0:
            errors.append("price must be positive")

        if not data.get("category"):
            errors.append("category is required")
        elif not isinstance(data["category"], str):
            errors.append("category must be a string")
        elif len(data["category"]) < 2:
            errors.append("category must be at least 2 characters")

        if errors:
            return {"status": "error", "code": 400, "message": "; ".join(errors), "data": None}

        # Retry logic duplicated
        retries = 0
        while retries < self.max_retries:
            try:
                result = self.db.insert("products", data)
                break
            except Exception as e:
                retries += 1
                if retries >= self.max_retries:
                    logger.error(f"Failed after {self.max_retries} retries: {e}")
                    raise
                wait_time = 2 ** retries
                logger.warning(f"Retry {retries}/{self.max_retries}, waiting {wait_time}s")
                time.sleep(wait_time)

        return {"status": "success", "code": 201, "message": "Product created", "data": result}

    def list_products(self, category=None, page=1, per_page=20):
        # Pagination logic duplicated from other services
        if page < 1:
            page = 1
        if per_page < 1:
            per_page = 1
        if per_page > 100:
            per_page = 100
        offset = (page - 1) * per_page

        query = f"SELECT * FROM products"
        count_query = "SELECT COUNT(*) FROM products"
        if category:
            query += f" WHERE category = '{category}'"
            count_query += f" WHERE category = '{category}'"
        query += f" LIMIT {per_page} OFFSET {offset}"

        # Retry logic duplicated
        retries = 0
        while retries < self.max_retries:
            try:
                results = self.db.query(query)
                total = self.db.query(count_query)[0]["count"]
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
        for product in results:
            if product.get("created_at"):
                dt = product["created_at"]
                if isinstance(dt, datetime):
                    product["created_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            if product.get("updated_at"):
                dt = product["updated_at"]
                if isinstance(dt, datetime):
                    product["updated_at"] = dt.strftime("%Y-%m-%dT%H:%M:%SZ")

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
