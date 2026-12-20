from odoo import fields, models


class SalonResource(models.Model):
    _name = "salon.resource"
    _description = "Salon Resource"
    _inherit = ["mail.thread"]
    _order = "name"

    name = fields.Char(required=True, tracking=True)
    resource_type = fields.Selection(
        [("room", "Room"), ("equipment", "Equipment")],
        required=True, default="room", tracking=True
    )
    capacity = fields.Integer(default=1)
    active = fields.Boolean(default=True)
    description = fields.Text()
    appointment_ids = fields.Many2many(
        "salon.appointment", "salon_appointment_resource_rel",
        "resource_id", "appointment_id", string="Appointments"
    )
