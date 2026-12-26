# Umrah Bus web

Use native Windows, Node 22.18+ on the 22.x line and npm. The verification machine ran 22.15.1 and npm 10.9.2 with transitive engine warnings. Use a separate local Django installation and PostgreSQL database. Allow the web origin http://localhost:3000 in Django CORS. Never put secrets in VITE variables.

```powershell
Set-Location E:\PROJECTS\Bus\umrah_web
npm ci
$env:VITE_API_BASE_URL = 'http://127.0.0.1:8000/api/'
npm run dev
```

Open http://localhost:3000/login with an active, verified company administrator or employee. The example API URL is the default. Keep its trailing slash. Restart Vite after changing it. Vite proxies /api/ to the configured backend origin. Use a same-origin /api/ reverse proxy in production. Refreshing a signed-in tab restores the session using a rotating HttpOnly cookie.

Use npm run lint, npm run typecheck, npm run build and npm audit. npm run format rewrites src. npm run preview serves dist locally and needs its own allowed origin for API access.

See [architecture](../docs/frontend/architecture.md), [screens](../docs/frontend/routes.md), [design](../docs/frontend/design-system.md), [API](../docs/frontend/api-integration.md), [gaps](../docs/frontend/backend-gaps.md) and [QA](../docs/frontend/qa-report.md).

## WEB 11.5

Start with [the component guide](../docs/frontend/component-guide.md) and [regular CSS guide](../docs/frontend/css-guide.md). Each route maps to a named folder in src/pages. Custom controls live under src/components. There is no Tailwind build step. See [the regression report](../docs/frontend/web-11.5.md) for the migration baseline.
