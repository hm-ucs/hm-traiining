from odoo import fields,api, models

class CrmLead(models.Model):
	_inherit="crm.lead"

	enquiry_source=fields.Selection([
		('website','Website'),
		('pos','POS'),
		('call','Call'),
		],default="website", string="Enquiry Source")

	enquiry_type=fields.Selection([
		('product','Product'),
		('service','Service'),
		], string="Enquiry Type")

	requested_service_id=fields.Many2one('product.template',string="Requested Service",domain=[('categ_id','=','service')])

	def action_mark_won(self):
		res=super().action_mark_won()
		for lead in self:
			if lead.enquiry_type=='product':
				self.env['sale.order'].create({
					'partner_id':lead.partner_id.id,
					'origin':lead.name,
					})

		if lead.enquiry_type=='service':
			order=self.env['sale.order'].create({
				'partner_id':lead.partner_id.id,
				'origin':lead.name,
				})

			self.env['sale.order.line'].create({
				'order_id':order.id,
				'product_id':lead.requested_service_id.product_variant_id.id,
				'product_uom_qty':1,
				})
		return res