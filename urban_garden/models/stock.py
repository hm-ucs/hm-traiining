from odoo import models, api, fields
from odoo.exceptions import ValidationError
import logging
_logger = logging.getLogger(__name__)

class StockPicking(models.Model):
    _inherit = "stock.picking"

    requires_inspection=fields.Boolean(store=True, compute="_compute_requires_inspections")
    damage_report = fields.Text(string="Damage Reported")
    damage_detected = fields.Boolean(string="Damage Detected")
    inspection_done=fields.Boolean(string="Inspection Completed")

    def _compute_requires_inspections(self):
        for picking in self:
            picking.requires_inspection=any(
                move.product_id.is_fragile
                for move in picking.move_ids
                )

    #Fragile product detection
    def button_validate(self):
        for picking in self:
            if picking.requires_inspection:
                if not picking.inspection_done:
                    raise ValidationError("Inspection is mandatory for fragile products.")

                if picking.damage_detected and not picking.damage_report:
                    raise ValidationError("Damage report is required when damage is detected.")
        return super().button_validate()





#Code for passing value from sale order line to Manufacturing Order...

class StockRule(models.Model):
    _inherit="stock.rule"

    def _prepare_mo_vals(self, product_id, product_qty, product_uom, location_dest_id, name, origin, company_id, values, bom):
        mo_vals=super()._prepare_mo_vals(product_id, product_qty, product_uom, location_dest_id, name, origin, company_id, values, bom)
        sale_line_id = values.get('sale_line_id')
        if sale_line_id:
            so_line = self.env['sale.order.line'].browse(sale_line_id)
            mo_vals.update({'urgent':so_line.urgent})

        return mo_vals