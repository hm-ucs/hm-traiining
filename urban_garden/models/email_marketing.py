from odoo import models, api

class EmailMarketingMixin(models.AbstractModel):
	_name="email.marketing.mixin"
	_description="Email Marketing Helper"

	@api.model
	def subscribe_and_send_welcome(self,email,name=False):
		if not email:
			return False

		MailingContact=self.env["mailing.contact"].sudo()
		Subscription=self.env["mailing.subscription"].sudo()

		#find or create contact
		contact=MailingContact.search([('email','=',email)],limit=1)
		if not contact:
			contact=MailingContact.create({
					'name':name or email,
					'email':email,
				})


		#get mailing list safely
		mailing_list=self.env.ref("urban_garden.mailing_list_urban", raise_if_not_found=False)

		#avoid duplicate subscription
		existing=Subscription.search([('contact_id','=',contact.id),
			('list_id','=',mailing_list.id)],limit=1)

		if not existing:
			Subscription.create({
				'contact_id':contact.id,
				'list_id':mailing_list.id,
				'opt_out':False,
				})

		#send welcome email campaign
		mailing=self.env.ref("urban_garden.welcome_mailing",raise_if_not_found=False)

		if not mailing:
			return False

        #Put mailing in queue (CORRECT in Odoo 19)
		if mailing.state == 'draft':
			mailing.action_put_in_queue()

		return True