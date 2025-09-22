# src/cli/main.py
import argparse
import json
from src.services.product_service import ProductService, ProductError
from src.services.customer_service import CustomerService
from src.services.order_service import OrderService
from src.services.payment_service import PaymentService, PaymentError
from src.services.report_service import ReportService

class ProductCLI:
    def __init__(self):
        self.product_service = ProductService()

    def cmd_product_add(self, args):
        try:
            p = self.product_service.add_product(
                args.name, args.sku, args.price, args.stock, args.category
            )
            print("Created product:")
            print(json.dumps(p, indent=2, default=str))
        except ProductError as e:
            print("Error:", e)

    def cmd_product_list(self, args):
        ps = self.product_service.list_products(limit=100)
        print(json.dumps(ps, indent=2, default=str))


class CustomerCLI:
    def __init__(self):
        self.customer_service = CustomerService()

    def cmd_customer_add(self, args):
        try:
            c = self.customer_service.create_customer(
                args.name, args.email, args.phone, args.city
            )
            print("Created customer:")
            print(json.dumps(c, indent=2, default=str))
        except ValueError as e:
            print("Error:", e)

class OrderCLI:
    def __init__(self):
        self.order_service = OrderService()

    def cmd_order_create(self, args):
        items = []
        for item in args.item:
            try:
                pid, qty = item.split(":")
                items.append({"prod_id": int(pid), "quantity": int(qty)})
            except Exception:
                print("Invalid item format:", item)
                return
        try:
            ord = self.order_service.create_order(args.customer, items)
            print("Order created:")
            print(json.dumps(ord, indent=2, default=str))
        except Exception as e:
            print("Error:", e)

    def cmd_order_show(self, args):
        try:
            o = self.order_service.get_order_details(args.order)
            print(json.dumps(o, indent=2, default=str))
        except Exception as e:
            print("Error:", e)

    def cmd_order_cancel(self, args):
        try:
            o = self.order_service.cancel_order(args.order)
            print("Order cancelled (updated):")
            print(json.dumps(o, indent=2, default=str))
        except Exception as e:
            print("Error:", e)


class PaymentCLI:
    def __init__(self):
        self.payment_service = PaymentService()

    def cmd_payment_create(self, args):
        try:
            p = self.payment_service.create_payment(args.order, args.amount, args.method)
            print("Payment created:")
            print(json.dumps(p, indent=2, default=str))
        except PaymentError as e:
            print("Error:", e)

    def cmd_payment_show(self, args):
        try:
            p = self.payment_service.get_payment_by_id(args.payment)
            print(json.dumps(p, indent=2, default=str))
        except PaymentError as e:
            print("Error:", e)

    def cmd_payment_update(self, args):
        try:
            p = self.payment_service.update_payment_status(args.payment, args.status)
            print("Payment updated:")
            print(json.dumps(p, indent=2, default=str))
        except PaymentError as e:
            print("Error:", e)

class ReportCLI:
    def __init__(self):
        self.report_service = ReportService()

    def cmd_top_products(self, args):
        top = self.report_service.get_top_selling_products()
        print("Top Selling Products:")
        print(top)

    def cmd_total_revenue(self, args):
        revenue = self.report_service.get_total_revenue_last_month()
        print(f"Total Revenue Last Month: {revenue}")

    def cmd_total_orders_by_customer(self, args):
        orders = self.report_service.get_total_orders_by_customer()
        print("Total Orders By Customer:")
        print(orders)

    def cmd_customers_more_than_two_orders(self, args):
        customers = self.report_service.get_customers_more_than_n_orders()
        print("Customers with more than 2 orders:")
        print(customers)

class RetailCLI:
    def __init__(self):
        self.product_cli = ProductCLI()
        self.customer_cli = CustomerCLI()
        self.order_cli = OrderCLI()
        self.payment_cli = PaymentCLI()
        self.parser = self.build_parser()

    def build_parser(self):
        parser = argparse.ArgumentParser(prog="retail-cli")
        sub = parser.add_subparsers(dest="cmd")

        # Product commands
        p_prod = sub.add_parser("product", help="product commands")
        pprod_sub = p_prod.add_subparsers(dest="action")
        addp = pprod_sub.add_parser("add")
        addp.add_argument("--name", required=True)
        addp.add_argument("--sku", required=True)
        addp.add_argument("--price", type=float, required=True)
        addp.add_argument("--stock", type=int, default=0)
        addp.add_argument("--category", default=None)
        addp.set_defaults(func=self.product_cli.cmd_product_add)

        listp = pprod_sub.add_parser("list")
        listp.set_defaults(func=self.product_cli.cmd_product_list)

        # Customer commands
        pcust = sub.add_parser("customer")
        pcust_sub = pcust.add_subparsers(dest="action")
        addc = pcust_sub.add_parser("add")
        addc.add_argument("--name", required=True)
        addc.add_argument("--email", required=True)
        addc.add_argument("--phone", required=True)
        addc.add_argument("--city", default=None)
        addc.set_defaults(func=self.customer_cli.cmd_customer_add)

        # Order commands
        porder = sub.add_parser("order")
        porder_sub = porder.add_subparsers(dest="action")
        createo = porder_sub.add_parser("create")
        createo.add_argument("--customer", type=int, required=True)
        createo.add_argument("--item", required=True, nargs="+", help="prod_id:qty (repeatable)")
        createo.set_defaults(func=self.order_cli.cmd_order_create)

        showo = porder_sub.add_parser("show")
        showo.add_argument("--order", type=int, required=True)
        showo.set_defaults(func=self.order_cli.cmd_order_show)

        cano = porder_sub.add_parser("cancel")
        cano.add_argument("--order", type=int, required=True)
        cano.set_defaults(func=self.order_cli.cmd_order_cancel)

        # Payment commands
        ppay = sub.add_parser("payment", help="payment commands")
        ppay_sub = ppay.add_subparsers(dest="action")
        addpay = ppay_sub.add_parser("create")
        addpay.add_argument("--order", type=int, required=True)
        addpay.add_argument("--amount", type=float, required=True)
        addpay.add_argument("--method", required=True)
        addpay.set_defaults(func=self.payment_cli.cmd_payment_create)

        showpay = ppay_sub.add_parser("show")
        showpay.add_argument("--payment", type=int, required=True)
        showpay.set_defaults(func=self.payment_cli.cmd_payment_show)

        uppay = ppay_sub.add_parser("update")
        uppay.add_argument("--payment", type=int, required=True)
        uppay.add_argument("--status", required=True, choices=["PENDING", "SUCCESS", "FAILED", "REFUNDED"])
        uppay.set_defaults(func=self.payment_cli.cmd_payment_update)

        return parser

    def run(self):
        args = self.parser.parse_args()
        if not hasattr(args, "func"):
            self.parser.print_help()
            return
        args.func(args)


def main():
    cli = RetailCLI()
    cli.run()


if __name__ == "__main__":
    main()
