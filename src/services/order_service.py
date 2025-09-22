from typing import List, Dict
from src.dao.product_dao import ProductDAO
from src.dao.order_dao import OrderDAO
from src.dao.customer_dao import CustomerDAO

class OrderError(Exception):
    pass

class OrderService:
    def __init__(self):
        self.order_dao = OrderDAO()
        self.product_dao = ProductDAO()
        self.customer_dao = CustomerDAO()
    def create_order(self, customer_id: int, items: List[Dict]) -> Dict:
        customer = self.customer_dao.get_customer_by_id(customer_id)
        if not customer:
            raise OrderError(f"Customer with ID {customer_id} does not exist")

        # 1. Check stock for each item
        for item in items:
            prod_id = item["prod_id"]
            qty = item["quantity"]
            product = self.product_dao.get_product_by_id(prod_id)
            if not product:
                raise OrderError(f"Product {prod_id} does not exist")
            if (product.get("stock") or 0) < qty:
                raise OrderError(f"Not enough stock for product {prod_id}")

            # Store price for order_items
            item["price"] = product.get("price", 0)

        # 2. Deduct stock
        for item in items:
            prod_id = item["prod_id"]
            qty = item["quantity"]
            product = self.product_dao.get_product_by_id(prod_id)
            new_stock = (product.get("stock") or 0) - qty
            self.product_dao.update_product(prod_id, {"stock": new_stock})

        # 3. Compute total amount
        total_amount = sum(item["quantity"] * item["price"] for item in items)

        # 4. Create order and order_items
        return self.order_dao.create_order(customer_id, items, total_amount)

    def get_order_details(self, order_id: int) -> Dict:
        order = self.order_dao.get_order_by_id(order_id)
        if not order:
            raise OrderError(f"Order {order_id} not found")
        return order

    def cancel_order(self, order_id: int) -> Dict:
        order = self.order_dao.get_order_by_id(order_id)
        if not order:
            raise OrderError(f"Order {order_id} does not exist")
        if order.get("status") == "CANCELLED":
            raise OrderError(f"Order {order_id} is already cancelled")

        # Revert stock
        for item in order.get("items", []):
            prod_id = item["prod_id"]
            qty = item["quantity"]
            product = self.product_dao.get_product_by_id(prod_id)
            if product:
                new_stock = (product.get("stock") or 0) + qty
                self.product_dao.update_product(prod_id, {"stock": new_stock})

        # Cancel order
        return self.order_dao.cancel_order(order_id)
