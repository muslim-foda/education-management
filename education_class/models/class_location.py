from odoo import fields, models


class ClassLocation(models.Model):
    _name = "class.location"
    _description = "Class Location"

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="School",
        default=lambda self: self.env.company,
    )
