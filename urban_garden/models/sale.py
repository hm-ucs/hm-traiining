from odoo import models,fields,api
from odoo.exceptions import ValidationError


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    @api.constrains('product_id')
    def _check_eco_compliance(self):
        for line in self:
            company = line.order_id.company_id
            product = line.product_id.product_tmpl_id

            if company.urban_eco_policy and product.eco_grade == 'c':
                raise ValidationError(
                    "Eco Policy is enabled.\n"
                    "Products with Eco Grade C cannot be sold."
                )

    #for SO line to MO
    urgent=fields.Boolean(string="Urgent")
    def _prepare_procurement_values(self,*args, **kwargs):
        value=super()._prepare_procurement_values(*args, **kwargs)
        value["urgent"]=self.urgent
        return value


class saleorder(models.Model):
    _inherit="sale.order"

    urgent=fields.Boolean(string="Urgent")

    has_service_product=fields.Boolean(compute="_compute_has_service_product", store=True)
    
    @api.depends('order_line.product_id')
    def _compute_has_service_product(self):
        service_category=self.env.ref('product.product_category_services')
        for order in self:
            order.has_service_product=False

            if not service_category:
                continue

            for line in order.order_line:
                if line.product_id.categ_id == service_category:
                    order.has_service_product = True
                    break

   

    