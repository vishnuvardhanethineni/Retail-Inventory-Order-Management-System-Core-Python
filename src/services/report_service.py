# src/services/report_service.py
from src.dao.report_dao import ReportDAO

class ReportService:
    def __init__(self):
        self.report_dao = ReportDAO()

    def get_top_selling_products(self, limit: int = 5):
        return self.report_dao.top_selling_products(limit)

    def get_total_revenue_last_month(self):
        return self.report_dao.total_revenue_last_month()

    def get_total_orders_by_customer(self):
        return self.report_dao.total_orders_by_customer()

    def get_customers_more_than_n_orders(self, n: int = 2):
        return self.report_dao.customers_more_than_n_orders(n)
