# Travel requests folder handoff

Location: umrah_backend/travel_requests/

Group travel requests, lifecycle, traveler links, and submission snapshots.

## Files in this folder

- __init__.py — Marks this as a Python package.
- admin.py — Django Admin model registration and presentation.
- apps.py — Django application metadata.
- models.py — Database models and constraints for this app.
- serializers.py — API data validation and representation.
- urls.py — Maps app endpoint paths to views.
- views.py — Python source for Views in the travel_requests app.

## Child folders

- migrations/ — see migrations/HANDOFF.md

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
