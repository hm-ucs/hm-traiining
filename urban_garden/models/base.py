from odoo import models, fields

class ResCompany(models.Model):
    _inherit = "res.company"

    urban_eco_policy = fields.Boolean(
        string="Eco Policy Enabled",
        default=True
    )

    urban_default_eco_grade = fields.Selection(
        [
            ("a", "Grade A"),
            ("b", "Grade B"),
            ("c", "Grade C"),
        ],
        string="Default Eco Grade",
        default="b"
    )

    urban_manufacturing_enabled = fields.Boolean(
        string="Manufacturing Enabled",
        default=True
    )
