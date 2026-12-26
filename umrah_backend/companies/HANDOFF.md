# Companies folder handoff

Location: umrah_backend/companies/

Company tenancy, staff assignment, employee endpoints, and agent membership lifecycle.

## Files in this folder

- __init__.py — Marks this as a Python package.
- admin.py — Django Admin model registration and presentation.
- apps.py — Django application metadata.
- employee_serializers.py — Python source for Employee serializers in the companies app.
- membership_serializers.py — Python source for Membership serializers in the companies app.
- models.py — Database models and constraints for this app.
- permissions.py — REST endpoint/object access rules.
- serializers.py — API data validation and representation.
- urls.py — Maps app endpoint paths to views.

## Child folders

- migrations/ — see migrations/HANDOFF.md
- views/ — see views/HANDOFF.md

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
