from odoo import models, fields


class SalonClient(models.Model):
    _name = 'salon.client'
    _description = 'Salon Client'
    _order = 'name'

    name = fields.Char(string='Full Name', required=True)
    phone = fields.Char(string='Phone')
    email = fields.Char(string='Email')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(default=True)