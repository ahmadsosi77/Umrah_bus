# Api folder handoff

Location: umrah_web/src/api/

Axios boundary and feature-specific account, record, and passport HTTP calls.

## Files in this folder

- account.ts — Account registration, login, profile, and account API calls.
- axios.ts — Axios setup, session headers/refresh behavior, and error helpers.
- passports.ts — Passport and private document API operations.
- records.ts — Generic record CRUD and action API calls.

## Following a frontend feature

Start at the route or page, then follow its components and hooks into src/api/ and src/types/. Keep custom UI and regular CSS together. Django remains authoritative for access control.
