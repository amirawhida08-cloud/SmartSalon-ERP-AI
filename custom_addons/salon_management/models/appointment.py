
from datetime import timedelta
import pytz

from odoo import models, fields, api
from odoo.exceptions import ValidationError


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

    payment_ids = fields.One2many(
        'salon.payment',
        'appointment_id',
        string='Payments'
    )

    amount_paid = fields.Monetary(
        string='Total Paid',
        currency_field='currency_id',
        compute='_compute_payment_totals',
        store=True
    )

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

    @api.depends('service_price', 'payment_ids.amount')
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

    @api.constrains(
        'date_start',
        'duration',
        'salon_employee_id',
        'employee_id',
        'state'
    )
    def _check_appointment_conflicts(self):

        for appointment in self:

            # 1. Check duration
            if appointment.duration <= 0:
                raise ValidationError(
                    "La durée du rendez-vous doit être supérieure à zéro."
                )

            if not appointment.date_start or not appointment.date_end:
                continue

            # Only pending and confirmed appointments are checked
            if appointment.state not in ('pending', 'confirmed'):
                continue

            # 2. Check employee working schedule
            employee = appointment.salon_employee_id

            if employee:

                timezone_name = (
                    appointment.env.company.partner_id.tz
                    or 'Africa/Tunis'
                )

                try:
                    timezone = pytz.timezone(timezone_name)
                except pytz.UnknownTimeZoneError:
                    timezone = pytz.timezone('Africa/Tunis')

                start = fields.Datetime.to_datetime(
                    appointment.date_start
                )
                end = fields.Datetime.to_datetime(
                    appointment.date_end
                )

                if start.tzinfo is None:
                    start = pytz.UTC.localize(start)

                if end.tzinfo is None:
                    end = pytz.UTC.localize(end)

                local_start = start.astimezone(timezone)
                local_end = end.astimezone(timezone)

                working_days = {
                    0: employee.work_monday,
                    1: employee.work_tuesday,
                    2: employee.work_wednesday,
                    3: employee.work_thursday,
                    4: employee.work_friday,
                    5: employee.work_saturday,
                    6: employee.work_sunday,
                }

                # Check working day
                if not working_days[local_start.weekday()]:
                    raise ValidationError(
                        "Cet employé ne travaille pas ce jour."
                    )

                # Appointment must stay on the same local day
                if local_start.date() != local_end.date():
                    raise ValidationError(
                        "Le rendez-vous ne peut pas dépasser une journée."
                    )

                start_hour = (
                    local_start.hour
                    + local_start.minute / 60.0
                    + local_start.second / 3600.0
                )

                end_hour = (
                    local_end.hour
                    + local_end.minute / 60.0
                    + local_end.second / 3600.0
                )

                # Check working hours
                if (
                    start_hour < employee.work_start
                    or end_hour > employee.work_end
                ):
                    raise ValidationError(
                        "Le rendez-vous est en dehors des heures de travail."
                    )

                # Check break time
                if (
                    start_hour < employee.break_end
                    and end_hour > employee.break_start
                ):
                    raise ValidationError(
                        "Le rendez-vous chevauche la pause de l'employé."
                    )

            # 3. Check salon employee conflicts
            if appointment.salon_employee_id:

                domain = [
                    ('id', '!=', appointment.id),
                    (
                        'salon_employee_id',
                        '=',
                        appointment.salon_employee_id.id
                    ),
                    ('state', 'in', ['pending', 'confirmed']),
                    ('date_start', '<', appointment.date_end),
                    ('date_end', '>', appointment.date_start),
                ]

                if self.search_count(domain):
                    raise ValidationError(
                        "Cet employé a déjà un rendez-vous pendant cette période."
                    )

            # 4. Check Odoo user conflicts
            if appointment.employee_id:

                domain = [
                    ('id', '!=', appointment.id),
                    ('employee_id', '=', appointment.employee_id.id),
                    ('state', 'in', ['pending', 'confirmed']),
                    ('date_start', '<', appointment.date_end),
                    ('date_end', '>', appointment.date_start),
                ]

                if self.search_count(domain):
                    raise ValidationError(
                        "Cet utilisateur a déjà un rendez-vous pendant cette période."
                    )
