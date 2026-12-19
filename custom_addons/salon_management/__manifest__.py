
{
    'name': 'SmartSalon Management',
    'version': '1.0.0',
    'category': 'Services',
    'summary': 'Complete Salon Management ERP',
    'description': 'Manage salon clients, appointments, employees and services.',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/client_views.xml',
        'views/appointment_views.xml',
        'views/employee_views.xml',
        'views/service_views.xml',
	'views/payment_views.xml',
	'views/dashboard_views.xml',
	'views/revenue_views.xml',
    ],
    'installable': True,
    'application': True,
    'author': 'SmartSalon',
    'license': 'LGPL-3',
}
