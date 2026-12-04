from odoo import api, fields, models,Command

class SimpleProduction(models.Model):
    _name = 'simple.production'
    _description = 'Simple Production'
    _rec_name = 'product_id'

    product_id = fields.Many2one('product.product', string='Product', required=True)
    product_qty = fields.Integer(required=True,string='Quantity', default=1)
    bom_ids = fields.Many2many('simple.production.bom', required=True)
    simple_production_line_ids = fields.One2many('simple.production.lines', 'production_id', string='Lines', compute='_compute_product_id', store=True)
    production_state = fields.Selection([
        ('draft', 'Draft'),
        ('produced', 'Produced'),
    ], default='draft')

    def action_produce_btn(self):
        self.product_id.qty_available += self.product_qty
        self.production_state = 'produced'

    @api.depends('product_id', 'product_qty')
    def _compute_product_id(self):
        """ On change category ids select guest name"""
        for record in self:
            record.write({
                'simple_production_line_ids': [
                    Command.clear() ]})
            bom= record.env['simple.production.bom'].search([('product_id', '=', record.product_id)])
            bom_lines = bom.bom_line_ids
            for line in bom_lines:
                record.write({
                    'simple_production_line_ids': [
                        Command.create({
                            'product_id': line.product_id.id,
                            'to_consume': (record.product_qty * line.bom_qty)
                        })
                    ],
                })