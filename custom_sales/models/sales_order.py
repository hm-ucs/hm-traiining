from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = "sale.order"

    delivery_note = fields.Char(string="Delivery Note")
    priority_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
        ],
        string="Priority",
        default="medium",
    )
    is_urgent = fields.Boolean(string="Urgent")
    internal_remark = fields.Text(string="Internal Remark")

    c_amount=fields.Monetary(string="Amount",currency_field="currency_id")

    @api.onchange("is_urgent")
    def _onchange_is_urgent(self):
        if self.is_urgent:
            self.priority_level = "high"

    #passing delivery_note variable from sale_order to stock_picking(delivery action button)
    def action_confirm(self):
        _logger.info("SALE ORDER action_confirm called: %s", self.name)

        result = super().action_confirm()

        for order in self:
            _logger.info("Order confirmed: %s", order.name)
            for picking in order.picking_ids:
                _logger.info("Updating picking %s", picking.name)
                picking.delivery_note = order.delivery_note

        return result

    #passing delivery_note variable from sale_order to invoice when created
    def _prepare_invoice(self):

        vals=super()._prepare_invoice()
        _logger.info("Invoice created")

        vals["delivery_note"]=self.delivery_note
        return vals

    '''def _prepare_down_payment_invoice_values(self, order, so_lines):
                    vals = super()._prepare_down_payment_invoice_values(order, so_lines)
            
                    vals['priority_level'] = self.priority_level
                    return vals'''


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    priority_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
        ],
        string="Priority",
        default="medium",
    )

    #passing values from sale order line to regular invoice line
    def _prepare_invoice_line(self,**optional_values):
        values=super()._prepare_invoice_line(**optional_values)

        values["priority_level"]=self.priority_level
        return values

    #passing value from sale order to delivery order
    def _prepare_procurement_values(self, *args, **kwargs):
        values = super()._prepare_procurement_values(*args, **kwargs)

        _logger.info("preparing procurement values: %s", self.product_id.display_name,)

        values["delivery_note"] = self.order_id.delivery_note

        #sale order to delivery order line
        values["priority_level"] = self.priority_level

        return values

class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    priority_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
        ],
        string="Priority Level",
    )

    #MUST DO: Setting->Inventory->check Multi-Step Routes, check Replenish on Order (MTO)
    #And go to Inventory Module-> product -> Inventory tab -> check Replenish on Order (MTO)

    #THis method will pass sata from sale order line to purchase order line
    def _prepare_purchase_order_line_from_procurement(self, product_id, product_qty, product_uom, location_dest_id, name, origin, company_id, values, po):
        res = super()._prepare_purchase_order_line_from_procurement(product_id, product_qty, product_uom, location_dest_id, name, origin, company_id, values, po)

        sale_line_id = values.get("sale_line_id")

        if sale_line_id:
            so_line=self.env["sale.order.line"].browse(sale_line_id)
            res.update({'priority_level':so_line.priority_level})
        return res


#This both class is for invoicing...
class AccountMove(models.Model):
    _inherit="account.move"

    delivery_note = fields.Char(string="Delivery Note")

class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    priority_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
        ],
        string="Priority",
    )

'''class SaleAdvancePaymentInv(models.TransientModel):
    _inherit = "sale.advance.payment.inv"

    def _prepare_invoice_line_values(self, order, amount):
        vals = super()._prepare_invoice_line_values(order, amount)

        # Take priority from first sale order line
        so_line = order.order_line[:1]
        if so_line:
            vals["priority_level"] = so_line.priority_level

        return vals'''


#All below classes are for delivery order

class StockPicking(models.Model):
    _inherit = "stock.picking"

    delivery_note = fields.Char(string="Delivery Note", readonly=True)

class StockRule(models.Model):
    _inherit="stock.rule"
    _logger.info("----------------------stock rule called")

    def _get_stock_move_values(self, product_id, product_qty, product_uom, location_dest_id, name, origin, company_id, values):
        move_vals=super()._get_stock_move_values(product_id, product_qty, product_uom, location_dest_id, name, origin, company_id, values)    
        move_vals["priority_level"]=values.get("priority_level","0")
            
        return move_vals

class StockMove(models.Model):
    _inherit = "stock.move"

    priority_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
        ],
        string="Priority",
        default="medium",
    )

class StockMoveLine(models.Model):
    _inherit="stock.move.line"

    '''@api.model
                    def create(self,vals):
                        1/0
                        res = super().create(vals)
                        return res'''

    priority_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
        ],
        string="Priority",
        default="medium",
    )

    def create(self,vals_list):
        for vals in vals_list:
            move_id = vals.get("move_id")
            if move_id:
                move = self.env["stock.move"].browse(move_id)
                vals["priority_level"] = move.priority_level or "medium"
        return super().create(vals_list)
