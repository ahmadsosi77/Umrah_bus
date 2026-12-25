# Regular CSS guide

Import Name.css from the corresponding Name.tsx. Edit pages/Login/Login.css for login-specific spacing, components/Auth/AccountForm/AccountForm.css for shared account controls, and components/Shared/Button/Button.css for button presentation. Use a descriptive block name and element or modifier suffixes.

```css
.customer-note { color: var(--color-muted); padding-inline: 12px; }
.customer-note__label { font-weight: 600; }
@media (max-width: 650px) {
  .customer-note { padding-inline: 8px; }
}
```

Use margin-inline-start, padding-block, inset-inline-end and text-align start. Reserve direction overrides for mixed-direction content like telephone numbers. Keep responsive media queries in the owning file. Check the drawer transition at 960px and the compact login layout at 650px.

Global styles load once from main.tsx. Change palette and overlay color in styles/colors.css, spacing, shade strength and geometry in variables.css, fonts and type sizes in typography.css. global.css owns the native reset, accessible focus and motion defaults, and shared form and surface rules.

Edit Layout/Sidebar for navigation appearance, Layout/Navbar for company and account controls and Layout/Layout for column sizing and collapse behavior under src/components. AppBackground.css selects the approved asset and shade. Keep image 1 for web. The viewer's computed width, height and rotation are the sole runtime style exception.

No Tailwind utilities or @apply in custom code. No CSS-in-JS. Only a genuine shadcn primitive may require isolated Tailwind integration under components/ui. No such primitive currently ships. Restore only required tooling and a scoped primitive stylesheet if one is introduced. Keep ordinary custom CSS outside that scope.
