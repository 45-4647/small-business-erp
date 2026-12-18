from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class SmallBusinessSaleOrder(models.Model):
    _name = "small.business.sale.order"
    _description = "Small Business Sales Order"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_order desc, id desc"

    name = fields.Char(string="Order Reference", required=True, copy=False, readonly=True, default="New", tracking=True)
    customer_id = fields.Many2one("small.business.customer", required=True, tracking=True)
    date_order = fields.Datetime(default=fields.Datetime.now, required=True, tracking=True)
    order_line_ids = fields.One2many("small.business.sale.order.line", "order_id", string="Order Lines")
    amount_untaxed = fields.Float(compute="_compute_amounts", store=True)
    tax_rate = fields.Float(string="Tax Rate (%)", default=0.0)
    tax_amount = fields.Float(compute="_compute_amounts", store=True)
    amount_total = fields.Float(compute="_compute_amounts", store=True, tracking=True)
    state = fields.Selection([
        ("draft", "Quotation"),
        ("confirmed", "Confirmed"),
        ("done", "Completed"),
        ("cancel", "Cancelled"),
    ], default="draft", required=True, tracking=True)
    notes = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("small.business.sale.order") or "New"
        return super().create(vals_list)

    @api.depends("order_line_ids.subtotal", "tax_rate")
    def _compute_amounts(self):
        for order in self:
            untaxed = sum(order.order_line_ids.mapped("subtotal"))
            tax = untaxed * order.tax_rate / 100.0
            order.amount_untaxed = untaxed
            order.tax_amount = tax
            order.amount_total = untaxed + tax

    @api.constrains("tax_rate")
    def _check_tax_rate(self):
        for order in self:
            if order.tax_rate < 0 or order.tax_rate > 100:
                raise ValidationError("Tax rate must be between 0 and 100 percent.")

    def action_confirm(self):
        for order in self:
            if not order.order_line_ids:
                raise UserError(_("Add at least one order line before confirming."))
            quantities_by_product = {}
            for line in order.order_line_ids:
                quantities_by_product[line.product_id] = quantities_by_product.get(line.product_id, 0.0) + line.quantity
            for product, requested_qty in quantities_by_product.items():
                if product.quantity_on_hand < requested_qty:
                    raise UserError(_("Insufficient stock for %s.") % product.name)
            for product, requested_qty in quantities_by_product.items():
                product.quantity_on_hand -= requested_qty
            order.state = "confirmed"
        return True

    def action_done(self):
        for order in self:
            if order.state != "confirmed":
                raise UserError(_("Only confirmed orders can be completed."))
            order.state = "done"
        return True

    def action_cancel(self):
        for order in self:
            if order.state == "confirmed":
                quantities_by_product = {}
                for line in order.order_line_ids:
                    quantities_by_product[line.product_id] = quantities_by_product.get(line.product_id, 0.0) + line.quantity
                for product, returned_qty in quantities_by_product.items():
                    product.quantity_on_hand += returned_qty
            order.state = "cancel"
        return True

    def action_reset_to_draft(self):
        for order in self:
            if order.state == "confirmed":
                raise UserError(_("Cancel the confirmed order first to restore stock."))
            order.state = "draft"
        return True


class SmallBusinessSaleOrderLine(models.Model):
    _name = "small.business.sale.order.line"
    _description = "Small Business Sales Order Line"

    order_id = fields.Many2one("small.business.sale.order", required=True, ondelete="cascade")
    product_id = fields.Many2one("small.business.product", required=True)
    description = fields.Char(related="product_id.name", readonly=True)
    quantity = fields.Float(default=1.0, required=True)
    unit_price = fields.Float(required=True)
    subtotal = fields.Float(compute="_compute_subtotal", store=True)

    @api.onchange("product_id")
    def _onchange_product_id(self):
        if self.product_id:
            self.unit_price = self.product_id.sale_price

    @api.depends("quantity", "unit_price")
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.unit_price

    @api.constrains("quantity", "unit_price")
    def _check_line_values(self):
        for line in self:
            if line.quantity <= 0:
                raise ValidationError("Order quantity must be greater than zero.")
            if line.unit_price < 0:
                raise ValidationError("Unit price cannot be negative.")
