from odoo import api, fields, models,Command,_
from odoo.exceptions import ValidationError, UserError


class SimpleProduction(models.Model):
    _name = 'simple.production'
    _description = 'Simple Production'
    _rec_name = 'product_id'

    product_id = fields.Many2one('product.product', string='Product', required=True)
    product_qty = fields.Integer(required=True,string='Quantity', default=1)
    bom_ids = fields.Many2many('simple.production.bom', required=True)
    simple_production_line_ids = fields.One2many('simple.production.lines', 'production_id', string='Lines', compute='_compute_product_id', store=True, readonly=False)
    production_state = fields.Selection([
        ('draft', 'Draft'),
        ('waiting', 'Waiting All Products Ready'),
        ('produced', 'Produced'),
    ], default='draft')
    order_reference = fields.Char(string='Order ID', readonly=True, default=lambda self: _('New'), copy=False)
    order_id = fields.Many2one('purchase.order', 'Order', readonly=True)
    order_count = fields.Integer(compute='_compute_order_count')

    @api.model_create_multi
    def create(self, vals):
        """Creating sequence number.
        simple production number is generating"""
        for val in vals:
            if val.get('order_reference', _('New')) == _('New'):
                val['order_reference'] = self.env['ir.sequence'].next_by_code('simple.production')
        return super(SimpleProduction, self).create(vals)

    def action_produce_btn(self):
        """Produce button action
        checks all components availability
        return finished product into stock."""
        lines = self.simple_production_line_ids
        purchase_required = False
        order_lines = []
        for line in lines:
            if line.product_id.qty_available < line.to_consume:
                purchase_required =True
                self.production_state = 'waiting'
                required_qty = (line.to_consume-line.product_id.qty_available)
                line.availability = "Not Available"
                partner_id=line.product_id.seller_ids.partner_id
                order_lines.append({
                    'product_id': line.product_id.id,
                    'product_qty': required_qty,
                    'tax_ids': False,
                    "price_unit": line.product_id.standard_price,
                })
            else:
                line.availability = "Available"
        if purchase_required == True:
            if not self.order_id:
                po = self.env["purchase.order"].create({
                    "partner_id": partner_id.id,
                    "order_line": [Command.create(vals) for vals in order_lines],
                    "origin": self.order_reference,

                })
                self.order_id = po.id
        else:
            lines = self.simple_production_line_ids
            for line in lines:
                line.product_id.qty_available-=(line.to_consume)
            self.product_id.qty_available += self.product_qty
            self.production_state = 'produced'


    @api.depends('product_id', 'product_qty')
    def _compute_product_id(self):
        """Load the Components With required qty"""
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
                            'to_consume': (record.product_qty * line.bom_qty),
                        })
                    ],
                })

    @api.depends('order_id')
    def _compute_order_count(self):
        """Compute purchase order_id count
        order_id,order_count is used"""
        self.order_count = len(self.order_id)

    def action_view_purchase(self):
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.order',
            'view_mode': 'list,form',
            'res_id': self.order_id.id,
            'target': 'current',
            'domain': [('origin', '=', self.order_reference)],
        }