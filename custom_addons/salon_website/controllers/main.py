
import logging
import pytz
from datetime import datetime

from odoo import http, fields
from odoo.http import request
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class SalonWebsite(http.Controller):

    # ==========================================
    # SMARTSALON HOMEPAGE
    # ==========================================

    @http.route(
        ['/', '/salon'],
        type='http',
        auth='public',
        website=True
    )
    def home(self, **kwargs):

        services = request.env['salon.service'].sudo().search([
            ('active', '=', True)
        ])

        employees = request.env['salon.employee'].sudo().search([
            ('active', '=', True)
        ])

        return request.render(
            'salon_website.home_page',
            {
                'services': services,
                'employees': employees,
            }
        )

    # ==========================================
    # ONLINE BOOKING
    # ==========================================

    @http.route(
        '/salon/book',
        type='http',
        auth='public',
        website=True,
        methods=['GET', 'POST'],
        csrf=True
    )
    def booking(self, **post):

        services = request.env['salon.service'].sudo().search([
            ('active', '=', True)
        ])

        employees = request.env['salon.employee'].sudo().search([
            ('active', '=', True)
        ])

        values = {
            'services': services,
            'employees': employees,
            'error': False,
            'success': False,
        }

        if request.httprequest.method == 'POST':

            try:
                # Get form values
                client_name = (
                    post.get('client_name') or ''
                ).strip()

                phone = (
                    post.get('phone') or ''
                ).strip()

                email = (
                    post.get('email') or ''
                ).strip()

                date_value = post.get('date_start')

                # Validate required fields
                if not client_name or not phone or not date_value:
                    raise ValidationError(
                        "Veuillez remplir les champs obligatoires."
                    )

                if len(client_name) > 120:
                    raise ValidationError(
                        "Le nom est trop long."
                    )

                if len(phone) > 30:
                    raise ValidationError(
                        "Le numéro de téléphone est trop long."
                    )

                if len(email) > 254:
                    raise ValidationError(
                        "L'adresse email est trop longue."
                    )

                # Validate service and employee IDs
                service_id = int(post.get('service_id') or 0)
                employee_id = int(post.get('employee_id') or 0)

                service = request.env[
                    'salon.service'
                ].sudo().browse(service_id).exists()

                employee = request.env[
                    'salon.employee'
                ].sudo().browse(employee_id).exists()

                if not service or not service.active:
                    raise ValidationError("Service invalide.")

                if not employee or not employee.active:
                    raise ValidationError("Employé invalide.")

                # Convert Tunis local time to UTC
                local_timezone = pytz.timezone('Africa/Tunis')

                try:
                    local_date = datetime.strptime(
                        date_value,
                        '%Y-%m-%dT%H:%M'
                    )
                except ValueError:
                    try:
                        local_date = datetime.strptime(
                            date_value,
                            '%Y-%m-%dT%H:%M:%S'
                        )
                    except ValueError:
                        raise ValidationError("Date invalide.")

                local_date = local_timezone.localize(
                    local_date,
                    is_dst=None
                )

                date_start = (
                    local_date
                    .astimezone(pytz.UTC)
                    .replace(tzinfo=None)
                )

                if date_start <= fields.Datetime.now():
                    raise ValidationError(
                        "Veuillez choisir une date future."
                    )

                # Create or reuse client and create appointment
                with request.env.cr.savepoint():

                    Client = request.env[
                        'salon.client'
                    ].sudo()

                    client = Client.search([
                        ('phone', '=', phone)
                    ], limit=1)

                    if not client:
                        client = Client.create({
                            'name': client_name,
                            'phone': phone,
                            'email': email,
                        })

                    else:
                        update_values = {}

                        if email and not client.email:
                            update_values['email'] = email

                        if update_values:
                            client.write(update_values)

                    # Create appointment
                    request.env[
                        'salon.appointment'
                    ].sudo().create({
                        'name': 'New',
                        'client_id': client.id,
                        'salon_employee_id': employee.id,
                        'service_id': service.id,
                        'service': service.name,
                        'service_price': service.price,
                        'duration': service.duration / 60.0,
                        'date_start': date_start,
                        'state': 'pending',
                        'notes': 'Online booking',
                    })

                values['success'] = True

            except ValidationError as error:
                values['error'] = str(error)

            except (
                ValueError,
                TypeError,
                pytz.InvalidTimeError
            ):
                _logger.exception(
                    "SmartSalon booking input error"
                )

                values['error'] = (
                    "Veuillez vérifier les informations saisies."
                )

            except Exception:
                _logger.exception(
                    "SmartSalon online booking failed"
                )

                values['error'] = (
                    "Une erreur est survenue. Veuillez réessayer."
                )

        return request.render(
            'salon_website.booking_page',
            values
        )
