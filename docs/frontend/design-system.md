# Design system

The approved landscape Design/Background/1.webp is bundled locally as src/assets/backgrounds/makkah-landscape.webp (68,312 bytes). The portrait alternative stays in Design. A fixed center/cover pseudo-element crops the landscape across viewport sizes. Change --overlay (#18152d) and shade tokens in src/styles/colors.css and src/styles/variables.css. Auth uses 55%, dashboard 70%, sidebar 88%, operations 80%, tables 85% inside operations and viewer backdrop 90%. White panels keep body text independent of the photograph.

Primary violet #59426f, midnight #211d3b, gold #c99b4a, ivory #f8f6f3 and ink #252234 are regular CSS custom properties. Status colors accompany text. The base size is 16px with local IBM Plex Sans Arabic and Inter. Cards have a 12px radius. Desktop supports sidebar collapse. At 960px and below a dialog drawer replaces it. Wide tables scroll locally.

The Makkah photograph and shade layers live in components/Layout/AppBackground. Image 2 remains reserved for future mobile work. The shipped muted color remains #686575 to match the baseline. The original login, navigation, forms, table and image viewer proportions are preserved through local CSS.

Radix supplies accessible dialogs, dropdowns and tabs. Custom buttons, fields and modal composition use ordinary CSS. components.json retains aliases for possible future shadcn additions. No generated shadcn primitives are installed. Review [the CSS guide](css-guide.md) before adding one. Arabic defaults to RTL. The language control switches the document language and direction and stores the language preference.
