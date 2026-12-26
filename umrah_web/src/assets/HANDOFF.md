# Assets folder handoff

Location: umrah_web/src/assets/

Bundled visual resources. Private passport files must not be stored here.

## Files in this folder

- umrah-animated.svg — Frontend configuration or static resource umrah-animated.svg.
- umrah-logo.svg — Frontend configuration or static resource umrah-logo.svg.

## Child folders

- backgrounds/ — see backgrounds/HANDOFF.md

## Following a frontend feature

Start at the route or page, then follow its components and hooks into src/api/ and src/types/. Keep custom UI and regular CSS together. Django remains authoritative for access control.
