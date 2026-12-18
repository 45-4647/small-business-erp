from odoo.tests.common import TransactionCase


class TestSmallBusinessSalesOrder(TransactionCase):
    def setUp(self):
        super().setUp()
        self.customer = self.env["small.business.customer"].create({"name": "Test Customer"})
        self.product = self.env["small.business.product"].create({
            "name": "Test Product", "sku": "TEST-001", "sale_price": 100.0,
            "cost_price": 60.0, "quantity_on_hand": 5.0,
        })

    def test_order_total_and_stock_workflow(self):
        order = self.env["small.business.sale.order"].create({
            "customer_id": self.customer.id,
            "tax_rate": 15.0,
            "order_line_ids": [(0, 0, {
                "product_id": self.product.id,
                "quantity": 2.0,
                "unit_price": 100.0,
            })],
        })
        self.assertEqual(order.amount_untaxed, 200.0)
        self.assertEqual(order.tax_amount, 30.0)
        self.assertEqual(order.amount_total, 230.0)
        order.action_confirm()
        self.assertEqual(self.product.quantity_on_hand, 3.0)
        order.action_cancel()
        self.assertEqual(self.product.quantity_on_hand, 5.0)
