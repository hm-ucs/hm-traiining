from odoo import models, fields, api
from odoo.exceptions import ValidationError

class UrbanEcoAudit(models.Model):
    _name = "urban.eco.audit"
    _description = "Eco Grade Audit Log"
    _order = "changed_on desc"

    product_id = fields.Many2one(
        'product.template', required=True, ondelete='cascade'
    )
    old_grade = fields.Selection([
        ('eco', 'Eco'),
        ('non_eco', 'Non Eco'),
    ])
    new_grade = fields.Selection([
        ('eco', 'Eco'),
        ('non_eco', 'Non Eco'),
    ])
    changed_by = fields.Many2one(
        'res.users', required=True
    )
    changed_on = fields.Datetime(
        default=fields.Datetime.now, required=True
    )

    @api.model
    def write(self, vals):
        for product in self:
            if 'eco_grade' in vals:
                self.env['urban.eco.audit'].create({
                    'product_id': product.id,
                    'old_grade': product.eco_grade,
                    'new_grade': vals['eco_grade'],
                    'changed_by': self.env.user.id,
                })
        return super().write(vals)
