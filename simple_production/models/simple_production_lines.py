from odoo import fields, models

class SimpleProductionLines(models.Model):
    _name = 'simple.production.lines'
    _description = 'Simple Production Lines'

    production_id = fields.Many2one('simple.production',string='Production')
    product_id = fields.Many2one('product.product',string='Component')
    to_consume = fields.Float(string='To Consume')
    availability = fields.Char(string='Availability', readonly=True)