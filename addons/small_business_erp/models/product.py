from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SmallBusinessProductCategory(models.Model):
    _name = "small.business.product.category"
    _description = "Product Category"
    _order = "name"

    name = fields.Char(required=True)
    description = fields.Text()
    product_count = fields.Integer(compute="_compute_product_count", string="Products")

    @api.depends("product_ids")
    def _compute_product_count(self):
        for cat in self:
            cat.product_count = len(cat.product_ids)

    product_ids = fields.One2many("small.business.product", "category_id", string="Products")


class SmallBusinessProduct(models.Model):
    _name = "small.business.product"
    _description = "Small Business Product"
    _order = "name"

    name = fields.Char(required=True)
    sku = fields.Char(string="SKU", required=True, copy=False)
    description = fields.Text()
    category_id = fields.Many2one("small.business.product.category", string="Category")
    sale_price = fields.Float(string="Sale Price", required=True, default=0.0)
    cost_price = fields.Float(string="Cost Price", default=0.0)
    profit_margin = fields.Float(string="Profit Margin (%)", compute="_compute_profit_margin", store=True)
    quantity_on_hand = fields.Float(string="Quantity On Hand", default=0.0)
    reorder_level = fields.Float(string="Reorder Level", default=0.0, help="Alert when stock falls below this level")
    low_stock = fields.Boolean(string="Low Stock", compute="_compute_low_stock", store=True)
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ("sku_unique", "unique(sku)", "The SKU must be unique."),
    ]

    @api.depends("sale_price", "cost_price")
    def _compute_profit_margin(self):
        for product in self:
            if product.sale_price > 0:
                product.profit_margin = ((product.sale_price - product.cost_price) / product.sale_price) * 100
            else:
                product.profit_margin = 0.0

    @api.depends("quantity_on_hand", "reorder_level")
    def _compute_low_stock(self):
        for product in self:
            product.low_stock = product.reorder_level > 0 and product.quantity_on_hand <= product.reorder_level

    @api.constrains("sale_price", "cost_price", "quantity_on_hand")
    def _check_non_negative_values(self):
        for product in self:
            if product.sale_price < 0 or product.cost_price < 0 or product.quantity_on_hand < 0:
                raise ValidationError("Prices and stock quantities cannot be negative.")
