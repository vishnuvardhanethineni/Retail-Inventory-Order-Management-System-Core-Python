from src.config import get_supabase
class PaymentDAO:
    def __init__(self):
        self._sb=get_supabase()
    def create_payment(self,payload):
        payload["status"]="PENDING"
        payload["paid_at"]="now()"
        resp = self._sb.table("payments").insert(payload).execute()
        return resp.data[0] if resp.data else None
    def get_payment_by_id(self,payment_id):
        resp = self._sb.table("payments").select("*").eq("payment_id",payment_id).execute()
        return resp.data[0] if resp.data else None 
    def get_payment_by_order(self,order_id):
        return self._sb.table("payments").select("*").eq("order_id",order_id).execute().data
    def update_payment_status(self,payment_id,status):
        resp = self._sb.table("payments").update({"status":status}).eq("payment_id",payment_id).execute()
        return resp.data[0] if resp.data else None 
