# Components folder handoff

Location: umrah_web/src/components/

Reusable UI grouped by domain; route-level screens are in pages.

## Files in this folder

- No direct source files. This folder groups child folders; read their HANDOFF.md notes.

## Child folders

- Auth/ — see Auth/HANDOFF.md
- Customers/ — see Customers/HANDOFF.md
- Dashboard/ — see Dashboard/HANDOFF.md
- Layout/ — see Layout/HANDOFF.md
- Passports/ — see Passports/HANDOFF.md
- Shared/ — see Shared/HANDOFF.md

## Following a frontend feature

Start at the route or page, then follow its components and hooks into src/api/ and src/types/. Keep custom UI and regular CSS together. Django remains authoritative for access control.
