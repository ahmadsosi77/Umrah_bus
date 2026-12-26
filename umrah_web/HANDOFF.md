# Frontend handoff

## Responsibility

This React and TypeScript application provides the Umrah Bus browser experience. It supports Arabic RTL and English LTR, sends API calls to Django, and presents company, staff, customer, contract, travel request, and passport workflows. Django remains authoritative for authentication and access control.

## Read the source in this order

1. `src/main.tsx`: browser entry, global styles, router and query setup.
2. `src/App.tsx`: top-level error boundary, suspense, and session provider.
3. `src/routes/AppRoutes.tsx`: public and protected routes. `src/routes/navigation.ts` defines sidebar links.
4. The matching folder under `src/pages/`: screen composition and local CSS.
5. Imported folders under `src/components/`: reusable layout and feature UI.
6. `src/hooks/`, `src/context/`, and `src/locales/`: shared query, session, and language behavior.
7. `src/api/`: HTTP paths and request/response behavior.
8. `src/types/models.ts` and `src/utils/records.ts`: shared API shapes and record form/table setup.

Every source folder has its own `HANDOFF.md` with a direct file list. Custom pages and visual components stay in named folders with matching `.tsx` and regular `.css` files. Use logical CSS properties for RTL.

## Source map

| Folder | Responsibility |
| --- | --- |
| `src/api/` | Axios, account, record, and passport requests |
| `src/assets/` | Bundled backgrounds, logo, and animation |
| `src/components/` | Shared layout, auth, dashboard, passport, and record widgets |
| `src/context/` | Cross-route session state |
| `src/hooks/` | Shared data loading and language-aware text |
| `src/locales/` | Arabic/English initialization and shared labels |
| `src/pages/` | Route-level screens |
| `src/routes/` | Browser URLs, guards, and navigation metadata |
| `src/styles/` | Global CSS, tokens, palette, and typography |
| `src/types/` | Shared TypeScript data shapes |
| `src/utils/` | Record-specific form and table configuration |

## Important request and data boundaries

- The request path normally runs from route to page, shared component/hook, `src/api/`, then Django `/api/`.
- Keep access tokens in memory. Django uses an HttpOnly refresh cookie; do not persist tokens in local storage.
- Keep private passport image data in memory and do not bundle it under `src/assets/`.
- Keep endpoint paths in `src/api/`, route definitions in `src/routes/`, field labels in `src/locales/`, and shared shapes in `src/types/`.
- Never put secrets in `VITE_*` variables; frontend build variables are visible in browser output.

See [architecture](../docs/frontend/architecture.md), [screens and access](../docs/frontend/routes.md), [API integration](../docs/frontend/api-integration.md), [component guide](../docs/frontend/component-guide.md), and [CSS guide](../docs/frontend/css-guide.md).

Follow [RUN_FRONTEND.md](RUN_FRONTEND.md) to start the frontend locally.
