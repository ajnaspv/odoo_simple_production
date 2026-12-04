from odoo import api, fields, models, tools

class SimpleProductionComponents(models.Model):
    _name = 'simple.production.bom.lines'

    product_id = fields.Many2one('product.product', string='Components')
    bom_qty = fields.Float(string='Quantity', required=True,default=1)
    bom_id = fields.Many2one('simple.production.bom', string='Bom')