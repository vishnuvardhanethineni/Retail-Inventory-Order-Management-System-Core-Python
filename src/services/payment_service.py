# src/services/payment_service.py
from typing import Dict, Optional
from src.dao.payment_dao import PaymentDAO
from src.dao.order_dao import OrderDAO

class PaymentError(Exception):
    pass

class PaymentService:
    def __init__(self):
        self.payment_dao = PaymentDAO()
        self.order_dao = OrderDAO()

    def create_payment(self, order_id: int, amount: float, method: str) -> Dict:
        # 1. Check if order exists
        order = self.order_dao.get_order_by_id(order_id)
        if not order:
            raise PaymentError(f"Order with ID {order_id} does not exist")

        # 2. Check if order is already cancelled
        if order.get("status") == "CANCELLED":
            raise PaymentError(f"Cannot create payment for cancelled order {order_id}")

        # 3. Prepare payload
        payload = {
            "order_id": order_id,
            "amount": amount,
            "method": method,
        }

        # 4. Create payment
        payment = self.payment_dao.create_payment(payload)
        if not payment:
            raise PaymentError("Failed to create payment")

        return payment

    def get_payment_by_id(self, payment_id: int) -> Optional[Dict]:
        return self.payment_dao.get_payment_by_id(payment_id)

    def get_payments_by_order(self, order_id: int):
        return self.payment_dao.get_payment_by_order(order_id)

    def update_payment_status(self, payment_id: int, status: str) -> Dict:
        valid_statuses = ["PENDING", "SUCCESS", "FAILED", "REFUNDED"]
        if status not in valid_statuses:
            raise PaymentError(f"Invalid payment status: {status}")

        updated_payment = self.payment_dao.update_payment_status(payment_id, status)
        if not updated_payment:
            raise PaymentError(f"Payment with ID {payment_id} not found")

        return updated_payment
