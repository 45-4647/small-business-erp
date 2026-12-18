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
    order_count = fields.Integer(compute="_compute_order_count", string="Orders")

    @api.depends("order_ids")
    def _compute_order_count(self):
        for customer in self:
            customer.order_count = len(customer.order_ids)

    @api.constrains("email")
    def _check_email(self):
        for customer in self:
            if customer.email and ("@" not in customer.email or "." not in customer.email.split("@")[-1]):
                raise ValidationError("Please enter a valid email address.")
