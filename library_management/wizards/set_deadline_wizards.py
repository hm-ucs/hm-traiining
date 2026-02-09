from odoo import models, fields

class SetDeadlineWizard(models.TransientModel):
    _name = 'set.deadline.wizard'
    _description = 'Set Deadline Wizard'

    deadline = fields.Datetime(string="Deadline", required=True)

    def action_set_deadline(self):
        active_ids = self.env.context.get('active_ids', [])
        tasks = self.env['project.task'].browse(active_ids)
        tasks.write({'date_deadline': self.deadline})
        return {'type': 'ir.actions.act_window_close'}
