# Hooks folder handoff

Location: umrah_web/src/hooks/

Reusable data and language hooks.

## Files in this folder

- useData.ts — Shared cancellable React Query/Axios data hook.
- useText.ts — Language-aware Arabic/English text helper.

## Following a frontend feature

Start at the route or page, then follow its components and hooks into src/api/ and src/types/. Keep custom UI and regular CSS together. Django remains authoritative for access control.
