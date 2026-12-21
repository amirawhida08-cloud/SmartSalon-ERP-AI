from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class SalonService(models.Model):
    _name = "salon.service"
    _description = "Salon Service"
    _inherit = ["mail.thread"]
    _order = "name"

    name = fields.Char(required=True, tracking=True)
    description = fields.Text()

    duration = fields.Float(
        string="Duration (hours)",
        required=True,
        default=1.0,
        help="Expected service duration in hours.",
    )

    price = fields.Float(
        required=True,
        default=0.0,
        tracking=True,
    )

    active = fields.Boolean(default=True)

    appointment_ids = fields.One2many(
        "salon.appointment", "service_id"
    )

    appointment_count = fields.Integer(
        compute="_compute_appointment_count"
    )

    @api.constrains("duration", "price")
    def _check_service_values(self):
        for service in self:
            if service.duration <= 0:
                raise ValidationError(
                    _("Service duration must be greater than zero.")
                )

            if service.price < 0:
                raise ValidationError(
                    _("Service price cannot be negative.")
                )

    def _compute_appointment_count(self):
        for service in self:
            service.appointment_count = len(service.appointment_ids)