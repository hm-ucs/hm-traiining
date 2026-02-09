from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ProductTemplate(models.Model):
    _inherit = "product.template"

    eco_grade = fields.Selection([
        ('eco', 'Eco'),
        ('non_eco', 'Non Eco'),
    ], default='eco', tracking=True)

    eco_last_updated_by = fields.Many2one(
        'res.users', readonly=True
    )
    eco_last_updated_on = fields.Datetime(readonly=True)

    is_fragile = fields.Boolean(default=False)
    is_installation_service = fields.Boolean()
    plant_maintenance_cycle_days = fields.Integer()

    service_task_template_ids = fields.One2many(
    'urban.service.task.template',
    'product_tmpl_id',
    string="Service Tasks")

    sale_order_line_ids = fields.One2many(
        comodel_name='sale.order.line',
        inverse_name='product_id',
        compute='_compute_sale_order_lines',
        string="Recent Sale Orders",
        store=False
    )

    #this method will show last 5 records in new tab sale orders
    def _compute_sale_order_lines(self):
        for template in self:
            product_variants = template.product_variant_ids.ids

            if not product_variants:
                template.sale_order_line_ids = False
                continue

            lines = self.env['sale.order.line'].search(
                [
                    ('product_id', 'in', product_variants),
                    ('order_id.state', 'in', ['sale', 'done'])
                ],
                order='create_date desc',
                limit=5
            )

            template.sale_order_line_ids = lines



    #Constrain to add plant mainteance cycle days if product nature is plant
    @api.constrains('categ_id', 'plant_maintenance_cycle_days')
    def _check_plant_life(self):
        for rec in self:
            if rec.categ_id.name == 'Plants & Sampling' and not rec.plant_maintenance_cycle_days:
                raise ValidationError("Plants must have an maintanance cycle days.")

    #This constrain will check whether the is_fragile is checked in product of manufacturing and Pots & Containers
    @api.constrains('is_fragile', 'categ_id')
    def _check_fragile_stockable(self):
        for rec in self:
            if rec.is_fragile and rec.categ_id.name not in ['Manufacture Decor','Pots & Containers']:
                raise ValidationError("Fragile items must be stockable products.")

    #Rules are defined according to the category
    @api.constrains('categ_id', 'sale_ok', 'purchase_ok', 'type')
    def _check_urban_garden_product_rules(self):
        for product in self:
            if product.categ_id.name == 'Raw Material' and product.sale_ok:
                raise ValidationError("Raw Materials cannot be sold.")

            if product.categ_id.name == 'Manufacture Decor' and product.purchase_ok:
                raise ValidationError("Manufactured Decor cannot be purchased.")



    

   
            

   








