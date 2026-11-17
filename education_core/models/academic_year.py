from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AcademicYear(models.Model):
    _name = "academic.year"
    _description = "+ Year"

    name = fields.Char(
        string="Title",
        required=True,
        tracking=True,
    )

    start_date = fields.Date(
        required=True,
        tracking=True,
    )

    end_date = fields.Date(
        required=True,
        tracking=True,
    )

    divide_weightage = fields.Boolean(
        default=False,
    )

    session_status = fields.Selection(
        selection=[
            ("new", "New"),
            ("progress", "In Progress"),
            ("complete", "Complete"),
        ],
        default="new",
        required=True,
        tracking=True,
    )

    term_ids = fields.One2many(
        comodel_name="academic.term",
        inverse_name="academic_year_id",
    )

    description = fields.Html(
        string="Internal Notes",
    )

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
        "The term start date must be before or equal to its end date.",
    )

    @api.constrains("start_date", "end_date", "academic_year_id")
    def _check_term_dates_within_academic_year(self):
        for term in self:
            year = term.academic_year_id
            if (
                year
                and term.start_date
                and term.end_date
                and year.start_date
                and year.end_date
                and (term.start_date < year.start_date or term.end_date > year.end_date)
            ):
                raise ValidationError(
                    self.env._(
                        "The term dates must be within the academic year's duration."
                    )
                )
