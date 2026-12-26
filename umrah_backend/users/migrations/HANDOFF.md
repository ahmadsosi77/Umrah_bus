# Migrations folder handoff

Location: umrah_backend/users/migrations/

Database schema history. Add new migrations for model changes.

## Files in this folder

- 0001_initial.py — Recorded Django database-schema migration.
- 0002_user_email_verification_nonce_user_email_verified_and_more.py — Recorded Django database-schema migration.
- __init__.py — Marks this as a Python package.

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
