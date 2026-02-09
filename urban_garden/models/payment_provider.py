from odoo import models
from odoo.tools.float_utils import float_round


class PaymentTransaction(models.Model):
    _inherit = "payment.transaction"

    def _razorpay_prepare_order_payload(self, customer_id=None):
        """ Fix amount mismatch between Odoo and Razorpay Checkout """

        self.ensure_one()

        # Razorpay expects amount in paise (integer)
        amount_paise = int(
            float_round(self.amount, precision_digits=2) * 100
        )

        payload = {
            "amount": amount_paise,
            "currency": self.currency_id.name,  # MUST be INR
            "receipt": self.reference,
        }

        if customer_id:
            payload["customer_id"] = customer_id

        return payload
