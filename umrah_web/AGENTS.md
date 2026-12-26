# Umrah Bus frontend

- Keep architecture simple. Use page-based architecture under src/pages. No features directory.
- Every custom page and every custom visual component has its own folder containing Name.tsx and Name.css. Import the local regular CSS in the TSX file.
- Use regular CSS for every custom visual component and every custom page. Use logical properties for RTL. Keep shared tokens in src/styles.
- Tailwind is restricted to genuine shadcn/ui internals in src/components/ui. None currently require it. Keep custom application components outside that directory. No utility classes, @apply or static inline styles.
- Keep endpoint paths in src/api, routes in src/routes, shared types in src/types, language configuration and field labels in src/locales.
- Preserve Arabic RTL and English LTR, protected staff routes, request snapshots and memory-only access tokens and image URLs, and HttpOnly refresh cookies.
- No Docker. No Syncfusion. Run npm run lint, npm run typecheck and npm run build after changes.
