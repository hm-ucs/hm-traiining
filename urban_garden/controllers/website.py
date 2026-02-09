from odoo import http
from odoo.http import request

class UrbanGardenWebsite(http.Controller):
	@http.route('/urban/contact', type='http', auth='public', website=True)
	def urban_contact_page(self, **kw):
		return request.render('urban_garden.urban_contact_form_template', {})

	@http.route('/urban/contact/submit',type='http',auth='public',website=True,methods=['POST'],csrf=True)

	def urban_contact_form(self,**post):
		lead_vals={
		'name':post.get('subject') or 'Website Enquiry',
		'partner_name':post.get('name'),
		'email_from':post.get('email'),
		'phone':post.get('phone'),
		'description':post.get('message'),
		'enquiry_source':'website',
		'enquiry_type':post.get('enquiry_type'),
		}

		if post.get('service_id'):
			lead_vals['requested_service_id']=int(post.get('service_id'))

		lead=request.env['crm.lead'].sudo().create(lead_vals)

		if post.get('subscribe'):
			request.env["email.marketing.mixin"].subscribe_and_send_welcome(
					email=post.get('email'),
					name=post.get('name')
				)

		return request.render('urban_garden.thank_you_page',{})


	
