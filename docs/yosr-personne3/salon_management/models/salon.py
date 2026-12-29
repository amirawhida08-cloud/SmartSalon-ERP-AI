from datetime import timedelta

from odoo import api, fields, models


class SalonService(models.Model):
    _name = "salon.service"
    _description = "Service du salon"

    name = fields.Char("Service", required=True)
    price = fields.Float("Prix (DT)")
    duration = fields.Integer("Durée (min)", default=30)


class SalonEmployee(models.Model):
    _name = "salon.employee"
    _description = "Employé du salon"

    name = fields.Char("Nom", required=True)
    phone = fields.Char("Téléphone")
    service_ids = fields.Many2many("salon.service", string="Services")


class SalonResource(models.Model):
    _name = "salon.resource"
    _description = "Salle ou équipement"

    name = fields.Char("Nom", required=True)
    kind = fields.Selection([("room", "Salle"), ("equipment", "Équipement")], "Type", default="room")


class SalonAppointment(models.Model):
    _name = "salon.appointment"
    _description = "Rendez-vous"
    _order = "start desc"

    name = fields.Char("Cliente", required=True)
    phone = fields.Char("Téléphone")
    service_id = fields.Many2one("salon.service", "Service", required=True)
    employee_id = fields.Many2one("salon.employee", "Employé")
    resource_id = fields.Many2one("salon.resource", "Salle / équipement")
    start = fields.Datetime("Début", required=True)
    stop = fields.Datetime("Fin", compute="_compute_stop", store=True)
    state = fields.Selection(
        [("pending", "Pending"), ("confirmed", "Confirmed"),
         ("completed", "Completed"), ("cancelled", "Cancelled")],
        "Statut", default="pending")

    @api.depends("start", "service_id.duration")
    def _compute_stop(self):
        for rec in self:
            rec.stop = rec.start and rec.start + timedelta(minutes=rec.service_id.duration or 30)

    def action_confirm(self):
        self.state = "confirmed"

    def action_complete(self):
        self.state = "completed"

    def action_cancel(self):
        self.state = "cancelled"
