from odoo import models, fields


class UrbanProductFeedback(models.Model):
    _name = 'urban.product.feedback'
    _description = 'Product Feedback'
    _order = 'create_date desc'

    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    product_id = fields.Many2one('product.template', string='Product', required=True)
    rating = fields.Selection(
        [('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5')],
        required=True
    )
    feedback = fields.Text(required=True)
    is_published = fields.Boolean(default=True)
