# Users folder handoff

Location: umrah_backend/users/

UUID user model, roles, authentication, account flows, email, and permissions.

## Files in this folder

- __init__.py — Marks this as a Python package.
- admin.py — Django Admin model registration and presentation.
- apps.py — Django application metadata.
- authentication.py — Account authentication endpoints and SimpleJWT/browser refresh-cookie behavior.
- emails.py — Verification and recovery email helpers.
- models.py — Database models and constraints for this app.
- permissions.py — REST endpoint/object access rules.
- serializers.py — API data validation and representation.
- tokens.py — Signed email verification and password-recovery token helpers.
- urls.py — Maps app endpoint paths to views.

## Child folders

- migrations/ — see migrations/HANDOFF.md
- views/ — see views/HANDOFF.md

## Following a backend feature

Start at the app URL module, then follow the view, permission, serializer, and model. Check migrations for schema history. Shared API behavior is in api/; project settings and root URL mounting are in umrah_backend/umrah_backend/. Keep tenant scope and private document checks intact.
