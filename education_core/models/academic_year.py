from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AcademicYear(models.Model):
    _name = "academic.year"
    _description = "Academic Year"

    name = fields.Char(
        string="Title",
        required=True,
    )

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
    description = fields.Text()

    _date_range_check = models.Constraint(
        "CHECK(start_date <= end_date)",
        "The start date must be before or equal to the end date.",
    )


class AcademicTerm(models.Model):
    _name = "academic.term"
    _description = "Academic Term"

    name = fields.Char(
        string="Term Name",
        required=True,
    )

    start_date = fields.Date(required=True)
    end_date = fields.Date(required=True)

    weightage = fields.Float(default=0.0)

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

            # 3. Check term dates within academic year duration
            if term.start_date < year.start_date or term.end_date > year.end_date:
                raise ValidationError(
                    self.env._(
                        "The term dates must be within the academic year's duration."
                    )
                )
