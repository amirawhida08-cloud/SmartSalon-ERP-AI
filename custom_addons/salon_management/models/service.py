from odoo import models, fields


class SalonService(models.Model):
    _name = 'salon.service'
    _description = 'Salon Service'
    _order = 'category, name'

    name = fields.Char(
        string='Service Name',
        required=True
    )

    category = fields.Selection([
        ('coiffure', 'Coiffure'),
        ('esthetique', 'Esthétique'),
        ('manucure', 'Manucure'),
        ('pedicure', 'Pédicure'),
        ('spa', 'Spa & Massage'),
        ('soins', 'Soins du corps'),
    ], string='Category', required=True)

    price = fields.Monetary(
        string='Price',
        required=True,
        default=0.0,
        currency_field='currency_id'
    )

    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.ref(
            'base.TND', raise_if_not_found=False
        ) or self.env.company.currency_id,
        required=True
    )

    duration = fields.Float(
        string='Duration (Minutes)',
        required=True,
        default=30
    )

    description = fields.Text(string='Description')

    active = fields.Boolean(default=True)
