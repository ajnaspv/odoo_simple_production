from odoo import api, fields, models, tools

class SimpleProductionBom(models.Model):
    _name = 'simple.production.bom'
    _description = 'Simple Production Bom'
    _rec_name = 'product_id'

    product_id = fields.Many2one('product.product', string='Product', required=True)
    bom_line_ids = fields.One2many('simple.production.bom.lines','bom_id', required=True)