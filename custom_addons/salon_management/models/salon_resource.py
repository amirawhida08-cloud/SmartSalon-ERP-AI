
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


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

    @api.constrains("capacity")
    def _check_capacity(self):
        for resource in self:
            if resource.capacity <= 0:
                raise ValidationError(
                    _("Resource capacity must be greater than zero.")
                )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name"):
                vals["name"] = vals["name"].strip()
        return super().create(vals_list)

    def write(self, vals):
        if "name" in vals and vals["name"]:
            vals["name"] = vals["name"].strip()
        return super().write(vals)
