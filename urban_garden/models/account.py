from odoo import models,api,fields
from odoo.exceptions import ValidationError

class AccountMove(models.Model):
    _inherit = "account.move"

    accept=fields.Boolean(string="Accept")

    @api.constrains('invoice_origin')
    def _check_damage_before_invoice(self):
        for move in self:
            if move.move_type not in ('out_invoice', 'out_refund'):
                continue

            if not move.invoice_origin:
                continue

            pickings = self.env['stock.picking'].search([
                ('origin', '=', move.invoice_origin),
                ('damage_detected', '=', True),
            ], limit=1)

            if pickings:
                raise ValidationError(
                    "Invoice cannot be created.\n"
                    "Damage was reported during delivery.\n"
                    "Resolve the damage before invoicing."
                )

