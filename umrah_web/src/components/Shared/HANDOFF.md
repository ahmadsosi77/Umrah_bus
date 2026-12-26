# Shared folder handoff

Location: umrah_web/src/components/Shared/

Reusable form, table, record, dialog, and value UI.

## Files in this folder

- No direct source files. This folder groups child folders; read their HANDOFF.md notes.

## Child folders

- Button/ — see Button/HANDOFF.md
- ContractTitle/ — see ContractTitle/HANDOFF.md
- CustomerName/ — see CustomerName/HANDOFF.md
- Field/ — see Field/HANDOFF.md
- Modal/ — see Modal/HANDOFF.md
- RecordDetails/ — see RecordDetails/HANDOFF.md
- RecordFields/ — see RecordFields/HANDOFF.md
- RecordList/ — see RecordList/HANDOFF.md
- Table/ — see Table/HANDOFF.md
- Value/ — see Value/HANDOFF.md

## Following a frontend feature

Start at the route or page, then follow its components and hooks into src/api/ and src/types/. Keep custom UI and regular CSS together. Django remains authoritative for access control.
