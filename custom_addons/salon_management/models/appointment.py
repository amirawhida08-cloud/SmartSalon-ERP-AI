
from datetime import timedelta

from odoo import models, fields, api


class SalonAppointment(models.Model):
    _name = 'salon.appointment'
    _description = 'Salon Appointment'
    _order = 'date_start desc'

    name = fields.Char(
        string='Appointment Reference',
        required=True,
        default='New'
    )

    client_id = fields.Many2one(
        'salon.client',
        string='Client',
        required=True
    )

    employee_id = fields.Many2one(
        'res.users',
        string='Employee'
    )

    salon_employee_id = fields.Many2one(
        'salon.employee',
        string='Salon Employee',
        domain=[('active', '=', True)]
    )

    service_id = fields.Many2one(
        'salon.service',
        string='Service'
    )

    service = fields.Char(
        string='Old Service',
        required=False
    )

    service_price = fields.Monetary(
        string='Total To Pay',
        currency_field='currency_id',
        default=0.0
    )

    currency_id = fields.Many2one(
        'res.currency',
        related='service_id.currency_id',
        string='Currency',
        store=True,
        readonly=True
    )

    # Payments linked to this appointment
    payment_ids = fields.One2many(
        'salon.payment',
        'appointment_id',
        string='Payments'
    )

    # Total amount already paid
    amount_paid = fields.Monetary(
        string='Total Paid',
        currency_field='currency_id',
        compute='_compute_payment_totals',
        store=True
    )

    # Remaining amount
    remaining_amount = fields.Monetary(
        string='Remaining Amount',
        currency_field='currency_id',
        compute='_compute_payment_totals',
        store=True
    )

    payment_status = fields.Selection([
        ('unpaid', 'Non payé'),
        ('partial', 'Partiellement payé'),
        ('paid', 'Payé'),
    ], string='Payment Status',
       compute='_compute_payment_totals',
       store=True)

    date_start = fields.Datetime(
        string='Start Date',
        required=True,
        default=fields.Datetime.now
    )

    duration = fields.Float(
        string='Duration (Hours)',
        default=1.0,
        required=True
    )

    date_end = fields.Datetime(
        string='End Date',
        compute='_compute_date_end',
        store=True
    )

    state = fields.Selection([
        ('pending', 'En attente'),
        ('confirmed', 'Confirmed'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='pending', required=True)

    notes = fields.Text(string='Notes')

    @api.onchange('service_id')
    def _onchange_service_id(self):
        for appointment in self:
            if appointment.service_id:
                appointment.service = appointment.service_id.name
                appointment.service_price = appointment.service_id.price
                appointment.duration = (
                    appointment.service_id.duration / 60.0
                )
            else:
                appointment.service = False
                appointment.service_price = 0.0

    @api.depends(
        'service_price',
        'payment_ids.amount'
    )
    def _compute_payment_totals(self):
        for appointment in self:
            paid = sum(appointment.payment_ids.mapped('amount'))

            appointment.amount_paid = paid
            appointment.remaining_amount = max(
                appointment.service_price - paid,
                0.0
            )

            if paid <= 0:
                appointment.payment_status = 'unpaid'
            elif paid < appointment.service_price:
                appointment.payment_status = 'partial'
            else:
                appointment.payment_status = 'paid'

    @api.depends('date_start', 'duration')
    def _compute_date_end(self):
        for appointment in self:
            if appointment.date_start:
                appointment.date_end = (
                    appointment.date_start
                    + timedelta(hours=appointment.duration or 0)
                )
            else:
                appointment.date_end = False
