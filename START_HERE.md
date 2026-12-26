# Start here — Umrah Bus

This guide is the reading order for someone new to this repository. The repository contains two application sides: a Django REST backend and a React frontend. Both are in this repository, but they run as separate processes and use separate setup files.

If you send only this file to an AI assistant, it can understand the project map and tell you which files to share next. It cannot inspect your local E: drive from this document. To review implementation details, give the assistant access to the repository or attach the relevant handoff and source files.

## First setup for a new developer

### Before opening the project

Install these tools on Windows:

- Git, to clone or update the repository.
- Python 3.13, for the backend and its virtual environment.
- Node.js 22.x (22.18 or newer) with npm, for the frontend.
- PostgreSQL, for the backend database.

If someone sent a project archive, extract it first. If they gave you GitHub access, clone the repository:

```powershell
git clone https://github.com/mohammed-zair/Bus.git
Set-Location Bus
```

The repository is private if its GitHub settings require access; ask the project owner to grant access. Never put passwords or database files into the repository.

### Know what “environment” means

There are two different things:

- `.venv` is a local Python package environment. Create it with `py -3.13 -m venv .venv`; it is not downloaded from the project and should not be shared or committed.
- `.env` is a local settings file containing database and Django configuration. Create it by copying `umrah_backend/.env.example` to `umrah_backend/.env`, then fill in your own local database password. Do not send or commit `.env`.

Node packages are installed separately by `npm ci` from the frontend lock file. No frontend `.env` file is required for the documented local setup; the API URL is set in that terminal before Vite starts.

### Start the backend

First create and start a local PostgreSQL database for this project. The example database role and name are `umrah_bus`; see [the backend run guide](umrah_backend/RUN_BACKEND.md) for the SQL and exact configuration fields.

Then in a PowerShell terminal:

```powershell
Set-Location .\umrah_backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and set `DB_NAME`, `DB_USER`, and `DB_PASSWORD` to the local database you created. Then run:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Keep this terminal open. The superuser is for Django Admin at `http://127.0.0.1:8000/admin/`; it is not automatically a company staff login for the frontend. The project owner/admin must set up the company and a business admin account in Django Admin before that account can use the staff workspace. During development, email verification/reset links print in this terminal.

### Start the frontend

Open a second PowerShell terminal and, from the repository root, run:

```powershell
Set-Location .\umrah_web
npm ci
$env:VITE_API_BASE_URL = 'http://127.0.0.1:8000/api/'
npm run dev
```

Keep this terminal open too. Visit `http://localhost:3000/login`. The backend must still be running in the first terminal. To stop either server, focus its terminal and press `Ctrl+C`.

For troubleshooting and the complete setup notes, use [RUN_BACKEND.md](umrah_backend/RUN_BACKEND.md) and [RUN_FRONTEND.md](umrah_web/RUN_FRONTEND.md). If PowerShell blocks activation of `.venv`, use `python -m pip` after activating from a permitted shell, or ask the project owner before changing machine-wide execution policy.

## Read in this order

1. Read [project handoff](HANDOFF.md) for the architecture, boundaries, and source map.
2. Read [backend handoff](umrah_backend/HANDOFF.md), then [backend run guide](umrah_backend/RUN_BACKEND.md).
3. Read [backend architecture](docs/backend-architecture.md) and [API reference](docs/api-reference.md). Then open the `HANDOFF.md` in the backend app you are changing.
4. Read [frontend handoff](umrah_web/HANDOFF.md) and [frontend run guide](umrah_web/RUN_FRONTEND.md).
5. Read [frontend architecture](docs/frontend/architecture.md), [routes and access](docs/frontend/routes.md), [API integration](docs/frontend/api-integration.md), and the [component guide](docs/frontend/component-guide.md). Then read the `HANDOFF.md` beside the page or component you are changing.
6. Follow the source imports from the route/page to the API module and backend URL, view, serializer, model, and permission. The local handoff notes describe each folder and its files.

## Folder and file map

```text
Bus/
  START_HERE.md            This reading plan and collaboration guide
  HANDOFF.md               Whole-project architecture and source map
  README.md                Existing project overview and initial setup
  docs/                    Architecture, API, frontend, and QA documentation
  Design/                  Original design assets supplied for the application
  umrah_backend/           Django project, API apps, migrations, and Python dependencies
    HANDOFF.md             Backend overview
    RUN_BACKEND.md         Native Windows setup and run steps
    requirements.txt       Python dependency entry point
    requirements/          Dependency handoff and dependency-file guidance
    api/                   Shared API errors and request middleware
    users/                 User model, account flows, tokens, permissions
    companies/             Company, employee, and agent membership workflows
    contracts/             Company contracts
    customers/             Traveler/customer records
    travel_requests/       Group travel requests and submission snapshots
    passports/             Passport records and private document handling
    umrah_backend/         Django settings and project-level routing/servers
  umrah_web/               React, TypeScript, Vite frontend
    HANDOFF.md             Frontend overview
    RUN_FRONTEND.md        Native Windows setup and run steps
    src/                   Application source; each source folder has HANDOFF.md
      api/                 HTTP client and feature API calls
      components/          Shared and feature UI components
      context/             Session state
      hooks/               Shared data and translation hooks
      locales/             Arabic/English setup and field labels
      pages/               Route-level screens
      routes/              URL declarations and navigation
      styles/              Global CSS, color, typography, and tokens
      types/                Shared TypeScript model shapes
      utils/                Record form/table configuration helpers
```

The exact set of source files can grow. Use the `HANDOFF.md` files in the folders for the current inventory; they are placed beside the code they describe.

## Give the project to ChatGPT or another reviewer

Start a new review by sharing `START_HERE.md`, the root `HANDOFF.md`, and the relevant side handoff. Ask the reviewer to request only the source files needed for the specific change. Then provide those files plus the relevant API/schema documentation. Do not send `.env`, passwords, tokens, private passport images, a real database dump, `.venv`, or `node_modules`.

Suggested first message:

> Read `START_HERE.md` and the relevant handoff files first. Summarize the request and trace the existing implementation before suggesting a change. Ask me for the specific source files you need; do not assume files or endpoint behavior that are not shown. Keep the existing Django/React structure, Arabic RTL and English LTR support, API permissions, and private document rules. Do not expose credentials or private data.

## Working boundaries

- Backend and frontend are separate applications; start them in separate terminals.
- PostgreSQL is the backend database. Never point the project at another application's database.
- Keep secrets in local ignored `.env` files. `.env.example` contains names and safe development defaults only.
- Passport documents are private. Do not share real document files or database contents in handoff material.
- API authorization is enforced by Django. Frontend route guards improve navigation but do not grant access.
- Do not add production credentials, private data, or environment files to Git.
