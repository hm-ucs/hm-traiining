from odoo import http
from odoo.http import request
from odoo.exceptions import ValidationError
import logging
_logger = logging.getLogger(__name__)

_logger.info("*****************************************REGISTER SUBMIT HIT")

class LibraryRegisterationController(http.Controller):

	@http.route('/library/register',auth="public",website=True)
	def library_register_form(self,**kw):
		return request.render('library_management.library_registration_form',{})

	@http.route('/library/register/submit', type='http',auth='public',methods=['POST'],website=True,csrf=False)
	def library_register_submit(self,**post):
		try:
			name=post.get('name')
			phone=post.get('phone')
			email=post.get('email')
			password=post.get('password')
			address=post.get('address')
			membership_date=post.get('membership_date')
			membership_type=post.get('membership_type')

			if not all([name,email,password,phone]):
				raise ValidationError("Required fields are missing")

			if request.env['res.users'].sudo().search_count([('login','=',email)]):
				raise ValidationError("This email already exists")

			partner = request.env['res.partner'].sudo().create({
                'name': name,
                'email': email,
                'phone': phone,
                'street': address,
            })

			request.env['res.users'].sudo()._signup_create_user({
			    'name': name,
			    'login': email,
			    'email': email,
			    'password': password,
			    'partner_id': partner.id,
			})

			user= request.env['res.users'].sudo().search([('login', '=', email)], limit=1)
			'''print("user",user)
												2/0'''

			request.env['library.member'].sudo().create({
			    'name': name,
			    'email': email,
			    'phone': phone,
			    'partner_id': partner.id,
			    'user_id': user.id,
			    'membership_type': membership_type,
			})

			request.session.authenticate(
			    credential={ 'login': email, 'password': password, 'type': 'password' },env=request.env
			)

			# Send confirmation email
			template = request.env.ref(
			    'library_management.email_template_library_registration',
			    raise_if_not_found=False
			)
 
 			#careerspecs06@gmail.com

			if template:
			    template.sudo().send_mail(user.id, force_send=True)


			return request.redirect('/my')
			_logger.info("*********************************ABOUT TO redirect TO /MY PAGE")



		except ValidationError as e:
			_logger.error("*****************************VALIDATION ERROR: %s", e)
			return request.render('library_management.library_registration_form',{'error':e.args[0]})