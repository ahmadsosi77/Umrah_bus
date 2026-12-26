# Project handoff — Umrah Bus

## What this repository contains

Umrah Bus is a web application for Umrah travel companies. It has a backend side and a frontend side:

| Side | Location | Main responsibility | Run guide |
| --- | --- | --- | --- |
| Backend | `umrah_backend/` | Django REST API, PostgreSQL data, authentication and authorization, private passport document access | [Run the backend](umrah_backend/RUN_BACKEND.md) |
| Frontend | `umrah_web/` | React web interface, Arabic/English presentation, forms, tables, and API requests | [Run the frontend](umrah_web/RUN_FRONTEND.md) |

Both sides are developed locally as independent processes. Vite proxies `/api/` requests to Django during development.

## Backend source map

- `umrah_backend/umrah_backend/`: Django settings, root URL configuration, ASGI and WSGI entry points.
- `umrah_backend/api/`: shared API exception response and request-ID middleware.
- `umrah_backend/users/`: UUID user model and manager, business roles, sign-in, registration, email verification, password workflows, and user permissions.
- `umrah_backend/companies/`: company records, one-company staff assignments, employee endpoints, agent memberships, and membership permissions/actions.
- `umrah_backend/contracts/`: contract data, serializers, and endpoints.
- `umrah_backend/customers/`: traveler/customer records scoped to companies and agents.
- `umrah_backend/travel_requests/`: group requests, travelers attached to requests, lifecycle rules, and immutable submission snapshots.
- `umrah_backend/passports/`: passport records, versioned images, validation, private storage, and authorized downloads.
- Each app's `migrations/` folder describes database schema changes. Treat committed migrations as history; create a new migration for a schema change.
- `umrah_backend/requirements.txt` is the dependency installation entry point. The `requirements/` directory explains dependency ownership and installation.

Typical request path: project URL -> app URL -> permission/view -> serializer and model -> PostgreSQL. Read [backend architecture](docs/backend-architecture.md) for tenancy, role, lifecycle, and document rules.

## Frontend source map

- `umrah_web/src/main.tsx` starts React and loads global CSS.
- `umrah_web/src/App.tsx` supplies the application boundary and session providers.
- `umrah_web/src/routes/` maps URLs to pages and creates visible navigation.
- `umrah_web/src/pages/` contains route-level screens; each page folder owns its page TSX and CSS.
- `umrah_web/src/components/` contains shared layout, form, table, record, passport, and dashboard UI.
- `umrah_web/src/api/` contains Axios setup and API calls. Keep endpoint construction here.
- `umrah_web/src/context/` owns browser session state.
- `umrah_web/src/hooks/` contains shared query and language helpers.
- `umrah_web/src/locales/` contains Arabic/English initialization and field labels.
- `umrah_web/src/styles/` contains global CSS, typography, palette, and tokens.
- `umrah_web/src/types/` contains shared frontend data shapes; `src/utils/` contains form/table resource configuration.
- `umrah_web/src/assets/` contains visual assets. Passport images received from the API remain in memory and are not written here.

Typical request path: route -> page -> shared component/hook -> `src/api/` -> `/api/` -> Django. The frontend guard is a user-interface aid; backend permissions remain authoritative. Read [frontend architecture](docs/frontend/architecture.md) and [API integration](docs/frontend/api-integration.md).

## Architecture and source-reading rules

- Preserve the existing page-based React structure and regular CSS approach. Keep each custom page/component in its own folder with a matching TSX and CSS file.
- Keep Arabic RTL and English LTR behavior. Reuse shared labels, layout, fields, and record components where appropriate.
- Keep tenant scoping, role checks, membership state, and private passport access in the backend.
- Inspect the matching `HANDOFF.md` in a folder before changing its files. Follow actual imports and API routes instead of assuming a folder owns behavior that lives elsewhere.
- Use a new Django migration for model changes. Never edit a deployed or external database by hand.
- No production deployment is described by these notes. Local setup instructions are in each side's run guide.

## Existing documentation

- [Backend architecture](docs/backend-architecture.md)
- [API reference](docs/api-reference.md)
- [Frontend architecture](docs/frontend/architecture.md)
- [Frontend screens and access](docs/frontend/routes.md)
- [Frontend API integration](docs/frontend/api-integration.md)
- [Frontend component guide](docs/frontend/component-guide.md)
- [Frontend design system](docs/frontend/design-system.md)
- [Frontend QA report](docs/frontend/qa-report.md)

Read [START_HERE.md](START_HERE.md) for the suggested order and a reusable reviewer prompt.
