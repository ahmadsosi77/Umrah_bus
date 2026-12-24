# Umrah Bus

Umrah Bus is a Django and Django REST Framework backend for a multi-company Umrah operations platform. This repository starts with the backend template only; business features will be added after architectural review.

## Stack

- Python 3.13 or newer
- Django 5.2 LTS
- Django REST Framework
- PostgreSQL with psycopg
- SimpleJWT, django-cors-headers, django-filter, drf-spectacular, python-dotenv

Direct dependencies are pinned in `umrah_backend/requirements.txt`.

## Structure

```text
Bus/
  .gitignore
  README.md
  umrah_backend/
    .env.example
    manage.py
    requirements.txt
    api/                 # Shared API exception handling and request IDs
    users/               # Custom user, roles, authentication and permissions
    umrah_backend/        # Central Django settings and entry points
```

Applications live directly inside `umrah_backend`, following the flat domain-app layout used by the Stark Card reference.

## Setup

Install Python 3.13 or newer and PostgreSQL 15 or newer. Create an independent development database and login:

```sql
CREATE ROLE umrah_bus LOGIN PASSWORD 'replace-with-a-local-password';
CREATE DATABASE umrah_bus OWNER umrah_bus ENCODING 'UTF8';
```

### Windows PowerShell

```powershell
cd E:\PROJECTS\Bus\umrah_backend
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

### Linux

```bash
cd /path/to/Bus/umrah_backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` for the local PostgreSQL database. The example values are for local development only. Production requires a secret key, explicit allowed hosts, and complete PostgreSQL settings; debug mode is rejected in production.

## Run

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open the Django Admin at `http://127.0.0.1:8000/admin/`. OpenAPI schema and Swagger UI are at `/api/schema/` and `/api/docs/`. Documentation is public in development and staff-only outside development.

## User roles

The short role names are `admin`, `agent`, and `user`. A business administrator uses the `admin` role without receiving Django staff or superuser privileges. Platform administrators are represented by Django superusers.

No registration, login, company, membership, travel, passport, or other operational API is included in this template.
