from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class SalonAppointment(models.Model):
    _name = "salon.appointment"
    _description = "Salon Appointment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "start_datetime desc"

    name = fields.Char(
        string="Reference", required=True, copy=False, readonly=True,
        default=lambda self: _("New"), tracking=True
    )
    customer_name = fields.Char(string="Customer Name", required=True, tracking=True)
    customer_email = fields.Char()
    customer_phone = fields.Char()
    employee_id = fields.Many2one(
        "salon.employee", required=True, ondelete="restrict", tracking=True
    )
    service_id = fields.Many2one(
        "salon.service", required=True, ondelete="restrict", tracking=True
    )
    resource_ids = fields.Many2many(
        "salon.resource", "salon_appointment_resource_rel",
        "appointment_id", "resource_id", string="Rooms / Equipment"
    )
    start_datetime = fields.Datetime(required=True, tracking=True)
    end_datetime = fields.Datetime(
        compute="_compute_end_datetime", store=True, tracking=True
    )
    duration = fields.Float(
        related="service_id.duration", store=True, readonly=True
    )
    price = fields.Float(related="service_id.price", store=True, readonly=True)
    state = fields.Selection(
        [
            ("pending", "Pending"),
            ("confirmed", "Confirmed"),
            ("cancelled", "Cancelled"),
            ("completed", "Completed"),
        ],
        default="pending", required=True, tracking=True
    )
    notes = fields.Text()

    @api.depends("start_datetime", "service_id.duration")
    def _compute_end_datetime(self):
        for appointment in self:
            if appointment.start_datetime and appointment.service_id:
                appointment.end_datetime = appointment.start_datetime + timedelta(
                    hours=appointment.service_id.duration
                )
            else:
                appointment.end_datetime = appointment.start_datetime

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "salon.appointment"
                ) or _("New")
        records = super().create(vals_list)
        records._check_availability()
        return records

def write(self, vals):
    if "state" in vals:
        allowed_transitions = {
            "pending": ["confirmed", "cancelled"],
            "confirmed": ["completed", "cancelled"],
            "cancelled": [],
            "completed": [],
        }

        for appointment in self:
            new_state = vals["state"]
            if new_state != appointment.state:
                allowed = allowed_transitions.get(appointment.state, [])
                if new_state not in allowed:
                    raise ValidationError(
                        _("Invalid appointment state transition.")
                    )

    result = super().write(vals)
    self._check_availability()
    return result
    @api.constrains("start_datetime", "service_id", "employee_id", "resource_ids", "state")
    def _check_availability(self):
        for appointment in self:
            if not appointment.start_datetime or not appointment.end_datetime:
                continue
            if appointment.state == "cancelled":
                continue

            domain = [
                ("id", "!=", appointment.id),
                ("state", "!=", "cancelled"),
                ("start_datetime", "<", appointment.end_datetime),
                ("end_datetime", ">", appointment.start_datetime),
            ]
            overlapping = self.search(domain)

            employee_conflict = overlapping.filtered(
                lambda other: other.employee_id == appointment.employee_id
            )
            if employee_conflict:
                raise ValidationError(
                    _("This employee already has an appointment during that period.")
                )

            for resource in appointment.resource_ids:
                resource_conflict = overlapping.filtered(
                    lambda other: resource in other.resource_ids
                )
                if resource_conflict:
                    raise ValidationError(
                        _("The resource '%s' is already booked during that period.")
                        % resource.display_name
                    )

    def action_confirm(self):
        self.write({"state": "confirmed"})

    def action_cancel(self):
        self.write({"state": "cancelled"})

    def action_complete(self):
        self.write({"state": "completed"})
    @api.constrains("start_datetime")
    def _check_start_datetime(self):
        now = fields.Datetime.now()

        for appointment in self:
            if appointment.start_datetime and appointment.start_datetime < now:
                raise ValidationError(
                    _("Appointment date cannot be in the past.")
                )
