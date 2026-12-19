
from odoo import models, fields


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
        ('beautician', 'Esthéticien(ne)'),
        ('receptionist', 'Réceptionniste'),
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

    active = fields.Boolean(
        string='Active',
        default=True
    )

    notes = fields.Text(string='Notes')
