# Views folder handoff

Location: umrah_backend/customers/views/

HTTP endpoint handlers. Follow URLs into permissions, serializers, and models.

## Files in this folder

- __init__.py — Marks this as a Python package.
- customers.py — Python source for Customers in the customers app.

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
