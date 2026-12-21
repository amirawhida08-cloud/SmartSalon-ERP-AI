from datetime import timedelta

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSalonAppointment(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.employee = cls.env["salon.employee"].create({
            "name": "Test Employee",
        })

        cls.employee2 = cls.env["salon.employee"].create({
            "name": "Test Employee 2",
        })

        cls.service = cls.env["salon.service"].create({
            "name": "Test Service",
            "duration": 1.5,
            "price": 50.0,
        })

        cls.room = cls.env["salon.resource"].create({
            "name": "Test Room",
            "resource_type": "room",
        })

        cls.start = fields.Datetime.now() + timedelta(days=1)

    def create_appointment(self, employee=None, resources=None, start=None):
        return self.env["salon.appointment"].create({
            "customer_name": "Test Customer",
            "employee_id": (employee or self.employee).id,
            "service_id": self.service.id,
            "start_datetime": fields.Datetime.to_string(start or self.start),
            "resource_ids": [(6, 0, (resources or self.env["salon.resource"]).ids)],
        })

    def test_appointment_reference(self):
        appointment = self.create_appointment()
        self.assertNotEqual(appointment.name, "New")

    def test_appointment_end_datetime(self):
        appointment = self.create_appointment()
        expected = self.start + timedelta(hours=1.5)
        self.assertEqual(appointment.end_datetime, expected)

    def test_employee_cannot_have_overlapping_appointments(self):
        self.create_appointment()

        with self.assertRaises(ValidationError):
            self.create_appointment(
                start=self.start + timedelta(minutes=30)
            )

    def test_resource_cannot_be_double_booked(self):
        self.create_appointment(resources=self.room)

        with self.assertRaises(ValidationError):
            self.create_appointment(
                employee=self.employee2,
                resources=self.room,
            )

    def test_cancelled_appointment_does_not_block_booking(self):
        appointment = self.create_appointment()
        appointment.action_cancel()

        new_appointment = self.create_appointment()
        self.assertTrue(new_appointment)

    def test_appointment_actions(self):
        appointment = self.create_appointment()

        appointment.action_confirm()
        self.assertEqual(appointment.state, "confirmed")

        appointment.action_complete()
        self.assertEqual(appointment.state, "completed")