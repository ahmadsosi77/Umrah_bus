# Web architecture

The starting repository revision was 6333312. The untracked vanilla Vite starter was converted in place. Following the Stark Card reference, the web application is a sibling of Django, with a single Vite entry, short module names, direct routes and one API client. TypeScript, staff access checks, Arabic direction, query cancellation and private image lifetimes are specific to Bus.

## Source inventory

```text
umrah_web/
  .env.example
  .gitignore
  README.md
  components.json
  eslint.config.js
  index.html
  package.json
  package-lock.json
  tsconfig.json
  vite.config.ts
  src/
    App.tsx
    Auth.tsx
    Dashboard.tsx
    Details.tsx
    Documents.tsx
    Layout.tsx
    Preview.tsx
    Records.tsx
    Table.tsx
    assets/
      backgrounds/
        makkah-landscape.webp
    core.ts
    data.ts
    main.tsx
    navigation.ts
    style.css
    ui.tsx
    utils.ts
```

Generated node_modules and dist are ignored. main mounts browser routing, query context, fonts and toasts. App checks access and lazy-loads screens inside an error boundary. navigation holds staff menu metadata and endpoint exceptions. Auth shares a form across account operations. Dashboard uses separate role views. Records maps URL parameters to list and detail queries. Details handles forms, actions and tabs. data holds column keys, field labels, write field sets and shared queries. The generic Row type trades compile-time field precision for reuse. Add typed serializers as resource contracts stabilize.

## Locked direct versions

### dependencies
- @fontsource-variable/inter 6.0.0
- @fontsource/ibm-plex-sans-arabic 6.0.0
- @hookform/resolvers 7.0.29
- @tanstack/react-query 5.108.9
- @tanstack/react-table 8.21.3
- axios 1.23.0
- class-variance-authority 0.7.1
- clsx 2.1.1
- i18next 27.2.17
- lucide-react 1.96.0
- radix-ui 1.9.1
- react 19.3.1
- react-dom 19.3.1
- react-hook-form 7.94.0
- react-i18next 18.0.5
- react-router-dom 7.18.8
- sonner 2.0.8
- tailwind-merge 3.7.3
- zod 4.6.7
### devDependencies
- @eslint/js 10.0.1
- @tailwindcss/vite 4.3.5
- @types/react 19.3.4
- @types/react-dom 19.3.0
- eslint 10.17.0
- prettier 3.10.3
- tailwindcss 4.3.5
- typescript 6.0.3
- typescript-eslint 8.77.0
- vite 8.4.6
