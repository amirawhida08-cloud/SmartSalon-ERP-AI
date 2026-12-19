
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SalonPayment(models.Model):
    _name = 'salon.payment'
    _description = 'Salon Payment'
    _order = 'payment_date desc'

    name = fields.Char(
        string='Payment Reference',
        required=True,
        default='New'
    )

    appointment_id = fields.Many2one(
        'salon.appointment',
        string='Appointment',
        required=True,
        ondelete='restrict'
    )

    client_id = fields.Many2one(
        'salon.client',
        string='Client',
        related='appointment_id.client_id',
        store=True,
        readonly=True
    )

    payment_date = fields.Datetime(
        string='Payment Date',
        default=fields.Datetime.now,
        required=True
    )

    amount = fields.Monetary(
        string='Amount Paid',
        required=True,
        currency_field='currency_id'
    )

    currency_id = fields.Many2one(
        'res.currency',
        related='appointment_id.currency_id',
        store=True,
        readonly=True
    )

    payment_method = fields.Selection([
        ('cash', 'Especes'),
        ('card', 'Carte bancaire'),
        ('bank', 'Virement bancaire'),
    ], string='Payment Method', required=True, default='cash')

    reference = fields.Char(string='Transaction Reference')

    notes = fields.Text(string='Notes')

    @api.constrains('amount', 'appointment_id')
    def _check_payment_amount(self):
        for payment in self:
            if payment.amount <= 0:
                raise ValidationError(
                    "Payment amount must be greater than zero."
                )

            appointment = payment.appointment_id

            if appointment and appointment.service_price > 0:
                total_paid = sum(
                    appointment.payment_ids.mapped('amount')
                )

                currency = appointment.currency_id

                if currency:
                    is_overpaid = (
                        currency.compare_amounts(
                            total_paid,
                            appointment.service_price
                        ) > 0
                    )
                else:
                    is_overpaid = (
                        total_paid > appointment.service_price
                    )

                if is_overpaid:
                    raise ValidationError(
                        "Payment rejected! Total payments cannot "
                        "exceed the service price."
                    )
