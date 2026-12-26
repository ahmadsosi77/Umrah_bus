# Umrah Bus

New to the repository? Start with [START_HERE.md](START_HERE.md). It explains what to install, how to create the local Python and settings environments, how to start both application sides, and what to read next. The [project handoff](HANDOFF.md) summarizes the architecture.

This repository contains a Django/PostgreSQL backend and a React/TypeScript frontend. The backend notes below describe its API and data layer; the frontend setup and source guides are in `umrah_web/` and `docs/frontend/`.

## Backend overview

Umrah Bus is a Django and PostgreSQL backend for Umrah companies, their staff and agents, travelers, group travel requests, and private passport documents. The current milestone implements Phases 01–07; frontend clients can use the documented APIs, but the backend is not a production deployment.

## Architecture

The backend is a single Django project in `umrah_backend/`. Apps are `api`, `users`, `companies`, `contracts`, `customers`, `travel_requests`, and `passports`. Django REST Framework serves JSON APIs, SimpleJWT handles bearer authentication, Django Admin handles platform setup, and drf-spectacular serves OpenAPI.

```text
Bus/
  .gitignore
  README.md
  docs/
    backend-architecture.md
    api-reference.md
    frontend-handoff.md
  umrah_backend/
    .env.example
    manage.py
    requirements.txt
    api/
    users/
    companies/
    contracts/
    customers/
    travel_requests/
    passports/
    umrah_backend/
```

See [backend architecture](docs/backend-architecture.md), [API reference](docs/api-reference.md), and [frontend handoff](docs/frontend-handoff.md).

## Native Windows setup

Use a local Python virtual environment and a native PostgreSQL installation. No container runtime is used.

```powershell
cd E:\PROJECTS\Bus\umrah_backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` for your machine. The direct Python dependencies are pinned in `requirements.txt`.

## PostgreSQL

Create an independent local role and database for this application (choose a local password and do not commit it):

```sql
CREATE ROLE umrah_bus LOGIN PASSWORD 'choose-a-local-password';
CREATE DATABASE umrah_bus OWNER umrah_bus;
```

Set `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` in `.env`. Never point these values at another project's database.

## Environment variables

| Name | Purpose |
| --- | --- |
| `DJANGO_ENV`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` | Runtime mode, signing secret, debug, and host allow-list. |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL connection. |
| `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS` | Explicit frontend origins. |
| `FRONTEND_BASE_URL` | Verification and password setup/recovery links. |
| `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `DEFAULT_FROM_EMAIL` | Console email for development or SMTP configuration. |
| `PASSWORD_RESET_TIMEOUT` | Expiry period in seconds for account recovery/setup tokens. |
| `PRIVATE_STORAGE_ROOT` | Private passport file root, separate from public media and static paths. |
| `MAX_PASSPORT_UPLOAD_BYTES`, `MAX_PASSPORT_IMAGE_PIXELS` | Passport image limits; defaults are 8 MiB and 40 million pixels. |

Development defaults to Django's console email backend. Production/staging require a strong `DJANGO_SECRET_KEY`, explicit database configuration, allowed hosts, and `DJANGO_DEBUG=false`.

## Migrate and create platform administrator

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The superuser uses Django Admin at `/admin/` to create a company, create a business user with role `admin`, and add that user through the company's staff assignment. Company administrators do not get Django staff access automatically. Company employees can then be created through the company employee API.

## API and private documents

- Swagger UI: `/api/docs/`
- OpenAPI schema: `/api/schema/`
- API root groups: `/api/users/`, `/api/companies/`, `/api/contracts/`, `/api/customers/`, `/api/travel-requests/`, `/api/passports/`

Passport images are validated JPEG/JPG or PNG and stored below `PRIVATE_STORAGE_ROOT`. Keep that directory backed up and access-controlled at the operating system level. It is not routed through `MEDIA_URL`; downloads require authenticated object-level access. Do not commit uploads. Set an absolute private directory path for deployments.

## Verify locally

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --noinput
python manage.py spectacular --validate --file schema.yml
python -m pip check
```

The schema command writes `schema.yml`, which is ignored by Git. API routes, role access, upload format, and lifecycle behavior are detailed in the linked docs.
