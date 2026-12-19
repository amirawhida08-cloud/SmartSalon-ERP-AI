
{
    'name': 'SmartSalon Website',
    'version': '1.0.0',
    'category': 'Website',
    'summary': 'Public salon website and online booking',
    'description': 'SmartSalon public website with services and online appointment booking.',
    'depends': [
        'website',
        'salon_management',
    ],
    'data': [
        'views/website_templates.xml',
    ],
    'installable': True,
    'application': True,
    'author': 'SmartSalon',
    'license': 'LGPL-3',
}
