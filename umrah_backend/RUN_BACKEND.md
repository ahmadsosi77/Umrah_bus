# Run the backend locally

These steps use native Windows PowerShell, Python, and PostgreSQL. Do not use another project's database. Do not add `.env` or database passwords to Git.

## 1. Prepare Python

From the repository root:

```powershell
Set-Location E:\PROJECTS\Bus\umrah_backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The dependency installation entry point is `requirements.txt`. See [`requirements/HANDOFF.md`](requirements/HANDOFF.md) for how dependencies are managed.

## 2. Create a local PostgreSQL database

Use a local PostgreSQL installation and a database dedicated to Umrah Bus. For example, in `psql`:

```sql
CREATE ROLE umrah_bus LOGIN PASSWORD 'choose-a-local-password';
CREATE DATABASE umrah_bus OWNER umrah_bus;
```

Choose your own local password. Do not reuse credentials from another project.

## 3. Configure the environment

```powershell
Copy-Item .env.example .env
```

Edit `umrah_backend/.env` with the local database values. `.env` is ignored by Git. Development email uses Django's console backend, which prints verification and recovery links to the backend terminal.

## 4. Migrate and start Django

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Keep the server terminal open. Django Admin is at `http://127.0.0.1:8000/admin/`; API docs are at `/api/docs/` and the schema is at `/api/schema/`.

## 5. Optional local checks

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py spectacular --validate --file schema.yml
python -m pip check
```

`schema.yml` is generated locally and ignored. `migrate` changes the configured local database, so confirm `.env` points to your Umrah Bus development database before running it.

## Backend request map

The root project settings and routes live in `umrah_backend/`. App URL modules mount the API from `users/`, `companies/`, `contracts/`, `customers/`, `travel_requests/`, and `passports/`. See each folder's `HANDOFF.md`, plus [backend architecture](../docs/backend-architecture.md) and [API reference](../docs/api-reference.md).
