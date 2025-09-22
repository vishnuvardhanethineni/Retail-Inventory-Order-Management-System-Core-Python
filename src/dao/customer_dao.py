# src/dao/product_dao.py
from typing import Optional, List, Dict
from src.config import get_supabase


class CustomerDAO:
    def __init__(self):
        self._sb = get_supabase

    def create_customer(
        self, name: str, email : str, phone : str , city : str
    ) -> Optional[Dict]:
        existing = self._sb().table("customers").select("*").eq("email", email).limit(1).execute()
        if existing.data:
            raise ValueError(f"Customer with email '{email}' already exists")
        payload = {"name": name, "email": email , "phone": phone , "city": city }

        self._sb().table("customers").insert(payload).execute()

        resp = self._sb().table("customers").select("*").eq("email", email).limit(1).execute()
        return resp.data[0] if resp.data else None

    def get_customer_by_email(self, email: str) -> Optional[Dict]:
        resp = self._sb().table("customers").select("*").eq("email", email).limit(1).execute()
        return resp.data[0] if resp.data else None
    
    def get_customer_by_id(self,id : int )->Optional[Dict]:
        resp = self._sb().table("customers").select("*").eq("cust_id",id).limit(1).execute()
        return resp.data[0] if resp.data else  None
    def get_customer_by_city(self, city: str) -> Optional[Dict]:
        resp = self._sb().table("customers").select("*").eq("city", city).execute()
        return resp.data if resp.data else None

    def update_customer(self, cust_id: int, fields: Dict) -> Optional[Dict]:
        """
        Update and then return the updated row (two-step).
        """
        self._sb().table("customers").update(fields).eq("cust_id", cust_id).execute()
        resp = self._sb().table("customers").select("*").eq("cust_id", cust_id).limit(1).execute()
        return resp.data[0] if resp.data else None

    def delete_customer(self, cust_id: int) -> Optional[Dict]:
        # fetch row before delete (so we can return it)
        existing = self._sb().table("orders").select("*").eq("cust_id",cust_id).execute()
        if not existing.data :
            raise ValueError(f"Customer with id '{cust_id}' already exists in orders")
        resp_before = self._sb().table("customers").select("*").eq("cust_id", cust_id).limit(1).execute()
        row = resp_before.data[0] if resp_before.data else None
        self._sb().table("customers").delete().eq("cust_id", cust_id).execute()
        return row

    def list_customers(self) -> List[Dict]:
        q = self._sb().table("customers").select("*").order("cust_id", desc=False).execute()
        return q.data or []
