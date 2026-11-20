from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class Session(models.Model):
    _name = "session"
    _description = " Session"

    name = fields.Char(
        string="Session",
        required=True,
    )

    start_date = fields.Date(
        required=True,
    )

    end_date = fields.Date(
        required=True,
    )

    state = fields.Selection(
        selection=[
            ("new", "New"),
            ("progress", "In Progress"),
            ("completed", "Completed"),
        ],
        default="new",
        required=True,
    )

    academic_year_ids = fields.One2many(
        comodel_name="academic.year",
        inverse_name="session_id",
    )

    @api.constrains("start_date", "end_date")
    def _check_session_dates(self):
        for record in self:
            if record.start_date and record.end_date:
                if record.start_date > record.end_date:
                    raise ValidationError(
                        self.env._("The session end date must be after the start date.")
                    )

    def progress_session(self):
        for record in self:
            if record.state != "new":
                raise UserError(self.env._("Only new sessions can be started."))

            record.state = "progress"

    def complete_session(self):
        for record in self:
            if record.state != "progress":
                raise UserError(
                    self.env._("Only sessions in progress can be completed.")
                )

            record.state = "completed"
