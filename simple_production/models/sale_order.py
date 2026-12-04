from odoo import fields,models

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def action_confirm(self):
        for order in self.order_line:
            if self.env.ref('simple_production.stock_route_simple_production') in order.product_id.route_ids:
                self.env['simple.production'].create({
                    'product_id': order.product_id.id,
                    'product_qty': order.product_uom_qty,
                })
        return super().action_confirm()