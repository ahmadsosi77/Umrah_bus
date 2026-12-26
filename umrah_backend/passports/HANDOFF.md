# Passports folder handoff

Location: umrah_backend/passports/

Passport records, image validation/versioning, private storage, and authorized downloads.

## Files in this folder

- __init__.py — Marks this as a Python package.
- admin.py — Django Admin model registration and presentation.
- apps.py — Django application metadata.
- models.py — Database models and constraints for this app.
- permissions.py — REST endpoint/object access rules.
- serializers.py — API data validation and representation.
- storage.py — Private passport-file storage and safe file handling.
- urls.py — Maps app endpoint paths to views.
- views.py — Python source for Views in the passports app.

## Child folders

- migrations/ — see migrations/HANDOFF.md

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
