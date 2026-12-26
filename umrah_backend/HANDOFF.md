# Backend handoff

## Responsibility

The backend is a single Django project using Django REST Framework and PostgreSQL. It owns validation, data integrity, role permissions, company isolation, authentication, and private passport document access. Frontend route guards do not replace backend access checks.

## Project layout

- `manage.py`: local Django command entry point.
- `umrah_backend/`: centralized settings, root URL table, and ASGI/WSGI entry points.
- `api/`: common API exception response and request-ID middleware.
- `users/`: UUID user model and manager, business roles, login/refresh, registration, verification, password workflows, and user permissions.
- `companies/`: company data, one-company staff assignments, employees, agent memberships, and membership actions.
- `contracts/`: company contract data and endpoints.
- `customers/`: traveler/customer records, agent ownership, and endpoints.
- `travel_requests/`: request lifecycle, traveler links, submission validation, and historical snapshots.
- `passports/`: passport records, versioned images, validation, private storage, and authorized downloads.
- Each app's `migrations/` folder records database schema changes. Create new migrations when models change.
- `requirements.txt`: dependency manifest. `requirements/` contains its handoff note.
- `.env.example`: safe names/defaults for local configuration. Copy it to an ignored `.env` for local work.
- `private_media/`: runtime-only private document storage. Do not put handoff files, public assets, or sample real passport images here.

## Read a feature

Start with `umrah_backend/urls.py` to see which app owns a URL prefix, then read the app's `urls.py`, view, permission, serializer, and model. Check its migration folder for schema history. Shared API behavior is under `api/`. See [architecture](../docs/backend-architecture.md) for role scope, tenant isolation, request lifecycle, and document handling, and [API reference](../docs/api-reference.md) for routes.

Each source folder has its own `HANDOFF.md` listing the direct files and child folders. The runtime `private_media/` folder is intentionally excluded from handoff notes because it may contain private files.

## Run and configure

Follow [RUN_BACKEND.md](RUN_BACKEND.md). It covers Python, PostgreSQL, environment setup, migrations, admin creation, local server startup, and schema/check commands. Do not point `.env` at another project's database or share local secrets.

## Main relationships

`Company` owns contracts, customers, passports, and travel requests. `CompanyStaff` attaches a staff user to one company. `AgentMembership` associates an agent with a company and its status controls access. A travel request links customers and snapshots traveler/passport details when submitted. Passport images are stored outside public media and served only through authenticated scoped endpoints.
