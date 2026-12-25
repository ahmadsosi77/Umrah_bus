# Design system

The approved landscape Design/Background/1.webp is bundled locally as src/assets/backgrounds/makkah-landscape.webp (68,312 bytes). The portrait alternative stays in Design. A fixed center/cover pseudo-element crops the landscape across viewport sizes. Change --overlay (#18152d) and shade tokens in src/style.css. Auth uses 55%, dashboard 70%, sidebar 88%, operations 80%, tables 85% inside operations and viewer backdrop 90%. White panels keep body text independent of the photograph.

Primary violet #59426f, midnight #211d3b, gold #c99b4a, ivory #f8f6f3 and ink #252234 are Tailwind theme tokens. Status colors accompany text. The base size is 16px with local IBM Plex Sans Arabic and Inter. Cards have a 12px radius. Desktop supports sidebar collapse. At 960px and below a dialog drawer replaces it. Wide tables scroll locally.

Use components.json and the cn helper for shadcn/ui conventions. The shared primitives are hand-written with Radix, class-variance-authority and Tailwind. ui.tsx owns Brand, Language, AppBackground, AuthLayout, Field, Button and Modal. Layout adds navigation and the account menu. Details uses Radix tabs. Table and Value format shared data. Documents controls the image dialog. Preview exposes controls and visual states in development.

Arabic is the default. Add interface pairs with useText and API field labels in data.ts. i18next switches HTML lang and dir, sends Accept-Language and saves only the language preference. Date-time displays use Asia/Damascus. Native date controls follow the browser locale.
