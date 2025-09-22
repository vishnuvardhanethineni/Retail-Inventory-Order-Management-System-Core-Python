from typing import List, Dict
from src.dao.customer_dao import CustomerDAO

class CustomerService:
    def __init__(self):
        self.customer_dao = CustomerDAO()

    def create_customer(self, name: str, email: str, phone: str, city: str | None = None) -> Dict:
        existing = self.customer_dao.get_customer_by_email(email)
        if existing:
            raise ValueError(f"Customer with email '{email}' already exists")
        return self.customer_dao.create_customer(name, email, phone, city)

    def list_customers(self) -> List[Dict]:
        return self.customer_dao.list_customers()

    def update_customer(self, cust_id: int, fields: Dict) -> Dict:
        # customer = self.customer_dao.get_customer_by_email(fields.get("email", ""))  # optional check
        return self.customer_dao.update_customer(cust_id, fields)

    def delete_customer(self, cust_id: int) -> Dict:
        return self.customer_dao.delete_customer(cust_id)
