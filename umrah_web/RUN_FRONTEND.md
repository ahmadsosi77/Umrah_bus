# Run the frontend locally

Use native Windows PowerShell and Node.js/npm. The frontend is a separate process from Django.

```powershell
Set-Location E:\PROJECTS\Bus\umrah_web
npm ci
$env:VITE_API_BASE_URL = 'http://127.0.0.1:8000/api/'
npm run dev
```

Start the backend separately using [`umrah_backend/RUN_BACKEND.md`](../umrah_backend/RUN_BACKEND.md). Open `http://localhost:3000/login`. Vite proxies `/api/` to the backend. Keep the API base URL's trailing slash. If it changes, restart Vite.

The local Django CORS configuration must allow `http://localhost:3000`. Never place private secrets in `VITE_*` variables because frontend variables are bundled into browser code.

Useful commands:

```powershell
npm run lint
npm run typecheck
npm run build
npm run preview
```

The URL map is in `src/routes/AppRoutes.tsx`; see each folder's `HANDOFF.md` and the [frontend route guide](../docs/frontend/routes.md). Use [`HANDOFF.md`](HANDOFF.md) for the source map.
