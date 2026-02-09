from odoo import models

class SaleAdvancePaymentInv(models.TransientModel):
    _inherit = 'sale.advance.payment.inv'
    def create_invoices(self):
        res = super().create_invoices()
        sale_orders = self.env['sale.order'].browse(
            self._context.get('active_ids', [])
        )
        for sale in sale_orders:
            sale.invoice_ids.invoice_line_ids.write({
                'priority_level': sale.priority_level
            })
        return res
