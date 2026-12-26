# Api folder handoff

Location: umrah_backend/api/

Shared API exception formatting and request-ID middleware.

## Files in this folder

- __init__.py — Marks this as a Python package.
- apps.py — Django application metadata.
- exceptions.py — Shared API exception-to-response handler.
- middleware.py — Request ID middleware for correlation.

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
