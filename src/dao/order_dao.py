from typing import List, Dict, Optional
from src.config import get_supabase

class OrderDAO:
    def __init__(self):
        self._sb = get_supabase

    def create_order(self, customer_id: int, items: List[Dict], total_amount: float) -> Dict:
        # 1. Insert into orders table
        order_payload = {"cust_id": customer_id, "total_amount": total_amount}
        self._sb().table("orders").insert(order_payload).execute()

        # 2. Fetch the inserted order
        resp = self._sb().table("orders").select("*").eq("cust_id", customer_id).order("order_id", desc=True).limit(1).execute()
        order = resp.data[0]

        # 3. Insert into order_items table
        for item in items:
            item_payload = {
                "order_id": order["order_id"],
                "prod_id": item["prod_id"],
                "quantity": item["quantity"],
                "price": item.get("price", 0)
            }
            self._sb().table("order_items").insert(item_payload).execute()

        # 4. Attach items to order
        order["items"] = items
        return order

    def get_order_by_id(self, order_id: int) -> Optional[Dict]:
        resp = self._sb().table("orders").select("*").eq("order_id", order_id).limit(1).execute()
        if not resp.data:
            return None
        order = resp.data[0]

        # Fetch associated items
        items_resp = self._sb().table("order_items").select("*").eq("order_id", order_id).execute()
        order["items"] = items_resp.data or []
        return order

    def cancel_order(self, order_id: int) -> Optional[Dict]:
        self._sb().table("orders").update({"status": "CANCELLED"}).eq("order_id", order_id).execute()
        return self.get_order_by_id(order_id)

    def list_orders(self, limit: int = 100) -> List[Dict]:
        resp = self._sb().table("orders").select("*").order("order_id", desc=False).limit(limit).execute()
        return resp.data or []
