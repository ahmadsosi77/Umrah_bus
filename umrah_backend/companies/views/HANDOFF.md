# Views folder handoff

Location: umrah_backend/companies/views/

HTTP endpoint handlers. Follow URLs into permissions, serializers, and models.

## Files in this folder

- __init__.py — Marks this as a Python package.
- agents.py — Python source for Agents in the companies app.
- companies.py — Python source for Companies in the companies app.
- employees.py — Python source for Employees in the companies app.

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
