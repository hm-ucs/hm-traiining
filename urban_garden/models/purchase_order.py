from odoo import fields,api,models

class PurchaseOrder(models.Model):
	_inherit="purchase.order"

	accept=fields.Boolean(string="Accept")

	#To pass value from PO to vendor bill
	def _prepare_invoice(self):
		value=super()._prepare_invoice()
		value['accept']=self.accept
		return value