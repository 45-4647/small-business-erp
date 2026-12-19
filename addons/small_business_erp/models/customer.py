from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SmallBusinessCustomer(models.Model):
    _name = "small.business.customer"
    _description = "Small Business Customer"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(string="Customer Name", required=True, tracking=True)
    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")
    address = fields.Text(string="Address")
    active = fields.Boolean(default=True)
    order_ids = fields.One2many("small.business.sale.order", "customer_id", string="Sales Orders")
    order_count = fields.Integer(compute="_compute_order_count", string="Orders", store=True)
    total_spent = fields.Float(compute="_compute_total_spent", string="Total Spent", store=True)

    @api.depends("order_ids")
    def _compute_order_count(self):
        for customer in self:
            customer.order_count = len(customer.order_ids)

    @api.depends("order_ids.amount_total", "order_ids.state")
    def _compute_total_spent(self):
        for customer in self:
            customer.total_spent = sum(
                o.amount_total for o in customer.order_ids if o.state in ("confirmed", "done")
            )

    @api.constrains("email")
    def _check_email(self):
        for customer in self:
            if customer.email and ("@" not in customer.email or "." not in customer.email.split("@")[-1]):
                raise ValidationError("Please enter a valid email address.")

    def action_view_orders(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Sales Orders",
            "res_model": "small.business.sale.order",
            "view_mode": "list,form",
            "domain": [("customer_id", "=", self.id)],
            "context": {"default_customer_id": self.id},
        }
