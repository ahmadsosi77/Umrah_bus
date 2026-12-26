# Umrah backend folder handoff

Location: umrah_backend/umrah_backend/

Central Django settings, root URL configuration, and ASGI/WSGI entry points.

## Files in this folder

- __init__.py — Marks this as a Python package.
- asgi.py — ASGI server entry point.
- settings.py — Central Django settings: apps, middleware, database, REST, auth, CORS, storage, and environment values.
- urls.py — Maps app endpoint paths to views.
- wsgi.py — WSGI server entry point.

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
