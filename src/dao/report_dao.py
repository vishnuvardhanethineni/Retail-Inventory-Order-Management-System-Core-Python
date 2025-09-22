# src/dao/report_dao.py
from src.config import get_supabase
from typing import List, Dict

class ReportDAO:
    def __init__(self):
        self._sb = get_supabase()

    def top_selling_products(self, limit: int = 5) -> List[Dict]:
        """
        Return top N selling products by total quantity.
        """
        resp = (
            self._sb
            .table("order_items")
            .select("prod_id, sum(quantity) as total_qty")
            .group("prod_id")
            .order("total_qty", desc=True)
            .limit(limit)
            .execute()
        )
        return resp.data or []

    def total_revenue_last_month(self) -> float:
        """
        Sum of all order_items.price * quantity for orders placed in last month.
        """
        resp = (
            self._sb
            .table("orders")
            .select("order_id")
            .gte("order_date", "now() - interval '1 month'")
            .execute()
        )
        order_ids = [o["order_id"] for o in resp.data] if resp.data else []

        if not order_ids:
            return 0.0

        items_resp = (
            self._sb
            .table("order_items")
            .select("quantity, price")
            .in_("order_id", order_ids)
            .execute()
        )
        items = items_resp.data or []
        total = sum(float(i["quantity"]) * float(i["price"]) for i in items)
        return total

    def total_orders_by_customer(self) -> List[Dict]:
        """
        Show total orders placed by each customer.
        """
        resp = (
            self._sb
            .table("orders")
            .select("cust_id, count(order_id) as total_orders")
            .group("cust_id")
            .execute()
        )
        return resp.data or []

    def customers_more_than_n_orders(self, n: int = 2) -> List[Dict]:
        """
        Return customers who placed more than n orders.
        """
        resp = (
            self._sb
            .table("orders")
            .select("cust_id, count(order_id) as total_orders")
            .group("cust_id")
            .having("count(order_id)", ">", n)
            .execute()
        )
        return resp.data or []
