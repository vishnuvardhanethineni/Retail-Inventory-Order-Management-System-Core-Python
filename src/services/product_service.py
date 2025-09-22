from typing import List, Dict
from src.dao.product_dao import ProductDAO

class ProductError(Exception):
    pass

class ProductService:
    def __init__(self):
        self.product_dao = ProductDAO()

    def add_product(self, name: str, sku: str, price: float, stock: int = 0, category: str | None = None) -> Dict:
        if price <= 0:
            raise ProductError("Price must be greater than 0")
        existing = self.product_dao.get_product_by_sku(sku)
        if existing:
            raise ProductError(f"SKU already exists: {sku}")
        return self.product_dao.create_product(name, sku, price, stock, category)

    def list_products(self, limit: int = 100) -> List[Dict]:
        return self.product_dao.list_products(limit=limit)

    def restock_product(self, prod_id: int, delta: int) -> Dict:
        if delta <= 0:
            raise ProductError("Delta must be positive")
        product = self.product_dao.get_product_by_id(prod_id)
        if not product:
            raise ProductError("Product not found")
        new_stock = (product.get("stock") or 0) + delta
        return self.product_dao.update_product(prod_id, {"stock": new_stock})

    def get_low_stock(self, threshold: int = 5) -> List[Dict]:
        all_products = self.product_dao.list_products(limit=1000)
        return [p for p in all_products if (p.get("stock") or 0) <= threshold]
