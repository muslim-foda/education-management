from datetime import timedelta

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AcademicYear(models.Model):
    _name = "academic.year"
    _description = "Academic Year"

    name = fields.Char(
        string="Title",
        required=True,
    )

    description = fields.Text()

    start_date = fields.Date(
        required=True,
    )

    end_date = fields.Date(
        required=True,
    )

    divide_weightage = fields.Boolean(
        default=False,
    )

    session_id = fields.Many2one(
        comodel_name="session",
        required=True,
        ondelete="cascade",
        index=True,
    )

    session_status = fields.Selection(
        related="session_id.state",
        string="Session Status",
        store=True,
        readonly=True,
    )

    term_ids = fields.One2many(
        comodel_name="academic.term",
        inverse_name="academic_year_id",
    )

    _date_range_check = models.Constraint(
        "CHECK(start_date <= end_date)",
        "The start date must be before or equal to the end date.",
    )

    @api.constrains("start_date", "end_date", "session_id")
    def _check_academic_year_dates(self):
        for year in self:
            if not year.session_id:
                raise ValidationError(self.env._("You must select a session."))

            session = year.session_id

            # 1. Academic Year must be within Session duration
            if year.start_date < session.start_date or year.end_date > session.end_date:
                raise ValidationError(
                    self.env._("The academic year must be within the session duration.")
                )

            # 2. Academic Year must not exceed one calendar year
            max_end_date = year.start_date + relativedelta(years=1) - timedelta(days=1)

            if year.end_date > max_end_date:
                raise ValidationError(
                    self.env._(
                        "The academic year duration cannot exceed one calendar year."
                    )
                )


class AcademicTerm(models.Model):
    _name = "academic.term"
    _description = "Academic Term"

    name = fields.Char(
        string="Term Name",
        required=True,
    )

    start_date = fields.Date(
        required=True,
    )

    end_date = fields.Date(
        required=True,
    )

    weightage = fields.Float(
        default=0.0,
    )

    academic_year_id = fields.Many2one(
        comodel_name="academic.year",
        required=True,
        ondelete="cascade",
        index=True,
    )

    _date_range_check = models.Constraint(
        "CHECK(start_date <= end_date)",
        "The term start date must be before or equal to the end date.",
    )

    @api.constrains(
        "start_date",
        "end_date",
        "academic_year_id",
    )
    def _check_term_dates(self):
        for term in self:
            year = term.academic_year_id

            # 1. Check session selection
            if not year.session_id:
                raise ValidationError(
                    self.env._("You cannot create a term without selecting a session.")
                )

            # 2. Check session status
            if year.session_status != "progress":
                raise ValidationError(
                    self.env._(
                        "You can only create terms when the session is In Progress."
                    )
                )

            # 3. Term dates must be within Academic Year duration
            if term.start_date < year.start_date or term.end_date > year.end_date:
                raise ValidationError(
                    self.env._(
                        "The term dates must be within the academic year's duration."
                    )
                )
