
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SalonEmployee(models.Model):
    _name = 'salon.employee'
    _description = 'Salon Employee'
    _order = 'name'

    name = fields.Char(
        string='Full Name',
        required=True
    )

    phone = fields.Char(string='Phone')
    email = fields.Char(string='Email')

    job_position = fields.Selection([
        ('hairdresser', 'Coiffeur'),
        ('beautician', 'Estheticien(ne)'),
        ('receptionist', 'Receptionniste'),
        ('manager', 'Manager'),
        ('other', 'Autre'),
    ], string='Position', required=True, default='hairdresser')

    specialty = fields.Char(string='Specialty')

    salary = fields.Float(string='Monthly Salary')

    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id
    )

    hire_date = fields.Date(
        string='Hiring Date',
        default=fields.Date.context_today
    )

    user_id = fields.Many2one(
        'res.users',
        string='Odoo Account',
        help='Optional Odoo account for this employee.'
    )

    # Working schedule
    work_monday = fields.Boolean(string='Monday', default=True)
    work_tuesday = fields.Boolean(string='Tuesday', default=True)
    work_wednesday = fields.Boolean(string='Wednesday', default=True)
    work_thursday = fields.Boolean(string='Thursday', default=True)
    work_friday = fields.Boolean(string='Friday', default=True)
    work_saturday = fields.Boolean(string='Saturday', default=True)
    work_sunday = fields.Boolean(string='Sunday', default=False)

    work_start = fields.Float(
        string='Work Start',
        default=9.0
    )

    work_end = fields.Float(
        string='Work End',
        default=18.0
    )

    break_start = fields.Float(
        string='Break Start',
        default=13.0
    )

    break_end = fields.Float(
        string='Break End',
        default=14.0
    )

    @api.constrains(
        'work_start',
        'work_end',
        'break_start',
        'break_end'
    )
    def _check_working_hours(self):
        for employee in self:
            if not (0 <= employee.work_start < employee.work_end <= 24):
                raise ValidationError(
                    "Les horaires de travail sont invalides."
                )

            if not (
                employee.work_start <= employee.break_start
                < employee.break_end <= employee.work_end
            ):
                raise ValidationError(
                    "La pause doit être comprise dans les heures de travail."
                )

    active = fields.Boolean(
        string='Active',
        default=True
    )

    notes = fields.Text(string='Notes')
