
from datetime import datetime, time, timedelta

from odoo import models, fields, api


class SalonDashboard(models.TransientModel):
    _name = 'salon.dashboard'
    _description = 'SmartSalon Dashboard'

    total_clients = fields.Integer(
        string='Total Clients',
        compute='_compute_dashboard'
    )

    today_appointments = fields.Integer(
        string="Today's Appointments",
        compute='_compute_dashboard'
    )

    total_revenue = fields.Monetary(
        string='Chiffre d affaires',
        currency_field='currency_id',
        compute='_compute_dashboard'
    )

    today_revenue = fields.Monetary(
        string="Revenus du jour",
        currency_field='currency_id',
        compute='_compute_dashboard'
    )

    month_revenue = fields.Monetary(
        string="Revenus du mois",
        currency_field='currency_id',
        compute='_compute_dashboard'
    )

    pending_payments = fields.Monetary(
        string='Paiements en attente',
        currency_field='currency_id',
        compute='_compute_dashboard'
    )

    pending_appointments = fields.Integer(
        string='En attente',
        compute='_compute_dashboard'
    )

    confirmed_appointments = fields.Integer(
        string='Confirmes',
        compute='_compute_dashboard'
    )

    done_appointments = fields.Integer(
        string='Termines',
        compute='_compute_dashboard'
    )

    cancelled_appointments = fields.Integer(
        string='Annules',
        compute='_compute_dashboard'
    )

    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )

    @api.depends()
    def _compute_dashboard(self):
        for record in self:
            today = fields.Date.context_today(record)

            start = datetime.combine(today, time.min)
            end = start + timedelta(days=1)

            month_start = today.replace(day=1)
            next_month = (
                month_start + timedelta(days=32)
            ).replace(day=1)

            month_start_dt = datetime.combine(
                month_start, time.min
            )
            next_month_dt = datetime.combine(
                next_month, time.min
            )

            appointments_model = self.env['salon.appointment']
            payments_model = self.env['salon.payment']

            record.total_clients = self.env[
                'salon.client'
            ].search_count([
                ('active', '=', True)
            ])

            record.today_appointments = appointments_model.search_count([
                ('date_start', '>=', fields.Datetime.to_string(start)),
                ('date_start', '<', fields.Datetime.to_string(end)),
                ('state', '!=', 'cancelled')
            ])

            record.pending_appointments = appointments_model.search_count([
                ('state', '=', 'pending')
            ])

            record.confirmed_appointments = appointments_model.search_count([
                ('state', '=', 'confirmed')
            ])

            record.done_appointments = appointments_model.search_count([
                ('state', '=', 'done')
            ])

            record.cancelled_appointments = appointments_model.search_count([
                ('state', '=', 'cancelled')
            ])

            all_payments = payments_model.search([])

            today_payments = payments_model.search([
                ('payment_date', '>=', fields.Datetime.to_string(start)),
                ('payment_date', '<', fields.Datetime.to_string(end))
            ])

            month_payments = payments_model.search([
                ('payment_date', '>=', fields.Datetime.to_string(month_start_dt)),
                ('payment_date', '<', fields.Datetime.to_string(next_month_dt))
            ])

            record.total_revenue = sum(
                all_payments.mapped('amount')
            )

            record.today_revenue = sum(
                today_payments.mapped('amount')
            )

            record.month_revenue = sum(
                month_payments.mapped('amount')
            )

            unpaid_appointments = appointments_model.search([
                ('payment_status', 'in', ['unpaid', 'partial']),
                ('state', '!=', 'cancelled')
            ])

            record.pending_payments = sum(
                unpaid_appointments.mapped('remaining_amount')
            )
