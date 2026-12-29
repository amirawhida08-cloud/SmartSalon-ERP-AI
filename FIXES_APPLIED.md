# SmartSalon ERP - fixes and validation

## Included in this archive

- Repaired the active appointment model: reference sequence, end-time calculation, state transitions, future-date validation, and employee/resource overlap checks.
- Reworked the website booking controller to create records using the current `salon.appointment` fields and to avoid the inactive legacy client model.
- Added working Odoo list/form/search views and the SmartSalon application menus for appointments, employees, services, and rooms/equipment.
- Updated the management manifest to load only the current models' access rules, sequence, and migrated views.
- Corrected website template references to current service/employee fields and duration units.

## Validation performed

- Python files pass `python -m compileall -q custom_addons`.
- XML files parse successfully.
- These checks do not replace installing the modules in a running Odoo 19 instance. Docker/database installation and browser booking flow have not been integration-tested here.

## Not yet implemented / intentionally inactive

- Legacy client, payment, revenue, and dashboard models/views are not loaded. Their fields do not match the active appointment model and need a deliberate data-model migration before activation.
- n8n workflows are still starter documentation; no end-to-end automation was configured or tested.

## First run

1. Copy `env.example` to `.env` and set a strong `POSTGRES_PASSWORD` and `N8N_ENCRYPTION_KEY`.
2. Copy `config/odoo.conf.example` to `config/odoo.conf`.
3. Set `db_password` in `config/odoo.conf` to exactly the same value as `POSTGRES_PASSWORD` in `.env`, and change `admin_passwd`.
4. Run `docker compose up -d` from the project root.
5. Open `http://localhost:8069`, create a database, and install **Salon Management** and **SmartSalon Website**.
