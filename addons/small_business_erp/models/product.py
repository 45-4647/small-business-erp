from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SmallBusinessProduct(models.Model):
    _name = "small.business.product"
    _description = "Small Business Product"
    _order = "name"

    name = fields.Char(required=True)
    sku = fields.Char(string="SKU", required=True, copy=False)
    description = fields.Text()
    sale_price = fields.Float(string="Sale Price", required=True, default=0.0)
    cost_price = fields.Float(string="Cost Price", default=0.0)
    quantity_on_hand = fields.Float(string="Quantity On Hand", default=0.0)
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ("sku_unique", "unique(sku)", "The SKU must be unique."),
    ]

    @api.constrains("sale_price", "cost_price", "quantity_on_hand")
    def _check_non_negative_values(self):
        for product in self:
            if product.sale_price < 0 or product.cost_price < 0 or product.quantity_on_hand < 0:
                raise ValidationError("Prices and stock quantities cannot be negative.")
