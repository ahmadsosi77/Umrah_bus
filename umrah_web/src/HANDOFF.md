# Frontend folder handoff

Location: umrah_web/src/

React application source grouped by API, pages, components, routes, state, and styles.

## Files in this folder

- App.css — Regular CSS styles for the Src component or page.
- App.tsx — Top-level React composition, providers, and error boundary.
- main.tsx — Browser entry point; mounts React and imports global styles.

## Child folders

- api/ — see api/HANDOFF.md
- assets/ — see assets/HANDOFF.md
- components/ — see components/HANDOFF.md
- context/ — see context/HANDOFF.md
- hooks/ — see hooks/HANDOFF.md
- locales/ — see locales/HANDOFF.md
- pages/ — see pages/HANDOFF.md
- routes/ — see routes/HANDOFF.md
- styles/ — see styles/HANDOFF.md
- types/ — see types/HANDOFF.md
- utils/ — see utils/HANDOFF.md

## Following a frontend feature

Start at the route or page, then follow its components and hooks into src/api/ and src/types/. Keep custom UI and regular CSS together. Django remains authoritative for access control.
