from odoo import models, fields,api

class project(models.Model):
	_inherit='project.project'

	sale_order_id=fields.Many2one('sale.order',readonly=True)


class UrbanServiceTaskTemplate(models.Model):
    _name = 'urban.service.task.template'

    name = fields.Char(required=True)
    service_stage = fields.Selection([
        ('site_visit', 'Site Visit'),
        ('installation', 'Installation'),
        ('qa', 'QA and Handover'),
    ], required=True)

    sequence = fields.Integer(default=10)

    product_tmpl_id = fields.Many2one(
        'product.template',
        required=True,
        ondelete='cascade'
    )

class ProjectTask(models.Model):
    _inherit = 'project.task'

    sale_line_id = fields.Many2one('sale.order.line')

    service_stage = fields.Selection([
        ('site_visit', 'Site Visit'),
        ('installation', 'Installation'),
        ('qa', 'QA and Handover'),
    ], required=True)

    is_service_task = fields.Boolean(default=False)

    completed = fields.Boolean(default=False)

    def action_mark_done(self):
        for task in self:
            if task.service_stage == 'site_visit':
                next_stage = 'installation'
            elif task.service_stage == 'installation':
                next_stage = 'qa'
            elif task.service_stage == 'qa':
                next_stage = None
            else:
                raise ValidationError("Invalid service stage.")

            task.completed = True

            if next_stage:
                task.project_id.task_ids.filtered(
                    lambda t: (
                        t.sale_line_id == task.sale_line_id and
                        t.service_stage == next_stage
                    )
                ).write({'active': True})

        return True


    @api.model
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('is_service_task'):
                return super().create(vals)

            if not vals.get('sale_line_id'):
                raise ValidationError(
                    "Service tasks must originate from a Sale Order."
                )

        return super().create(vals)

    @api.model
    def activate_first_task(self, project, sale_line):
        tasks = project.task_ids.filtered(
            lambda t: t.sale_line_id == sale_line
        ).sorted('sequence')

        if tasks:
            tasks[0].write({'active': True})
            tasks[1:].write({'active': False})


