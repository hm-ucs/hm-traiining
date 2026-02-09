from odoo import http
from odoo.http import request


class UrbanProductFeedbackController(http.Controller):

    @http.route(
        '/urban/product/feedback/submit',
        type='http',
        auth='user',
        website=True,
        methods=['POST']
    )
    def submit_product_feedback(self, **post):

        request.env['urban.product.feedback'].sudo().create({
            'partner_id': request.env.user.partner_id.id,
            'product_id': int(post.get('product_id')),
            'rating': post.get('rating'),
            'feedback': post.get('feedback'),
        })

        # Redirect back to same product page
        return request.redirect(post.get('return_url'))
