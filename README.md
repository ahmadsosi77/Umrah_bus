# Umrah Bus

Umrah Bus is a Django backend foundation. This phase provides project settings, a custom UUID user model, shared API handling, Django Admin, and OpenAPI documentation. It contains no operational business APIs.

## Stack

- Python 3.13 or newer
- Django 5.2 LTS and Django REST Framework
- PostgreSQL with psycopg
- SimpleJWT, django-cors-headers, django-filter, drf-spectacular, and python-dotenv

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
    api/                 # Shared API exceptions and request IDs
    users/               # Custom user model, permissions, and Admin
    umrah_backend/        # Central settings and Django entry points
```

## Setup

Install Python 3.13 or newer and PostgreSQL. Create an independent development database and login, then create and activate a virtual environment:

```powershell
cd E:\PROJECTS\Bus\umrah_backend
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `.env` values for the local PostgreSQL database. Production and staging require an explicit secret, database configuration, allowed hosts, and `DJANGO_DEBUG=false`.

## Run

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Django Admin is at `/admin/`; the schema is at `/api/schema/`; Swagger UI is at `/api/docs/`. Schema access is public in development and restricted to staff outside development.

The roles are `admin`, `agent`, and `user`. The `admin` business role does not grant Django staff or superuser privileges.
