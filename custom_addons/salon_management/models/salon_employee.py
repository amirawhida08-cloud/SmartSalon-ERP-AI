from odoo import api, fields, models


class SalonEmployee(models.Model):
    _name = "salon.employee"
    _description = "Salon Employee"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(string="Employee Name", required=True, tracking=True)
    email = fields.Char()
    phone = fields.Char()
    job_title = fields.Char(string="Job Title")
    active = fields.Boolean(default=True)
    notes = fields.Text()

    appointment_ids = fields.One2many(
        "salon.appointment", "employee_id", string="Appointments"
    )

    appointment_count = fields.Integer(
        compute="_compute_appointment_count",
        string="Appointment Count",
    )

    def _compute_appointment_count(self):
        for employee in self:
            employee.appointment_count = len(employee.appointment_ids)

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