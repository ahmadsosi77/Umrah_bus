# Component guide

## Add a page

Create pages/Example/Example.tsx and Example.css. Import the stylesheet and compose the screen. Register a lazy import and route in routes/AppRoutes.tsx. Use the existing Guard for staff and its admin option for administrator access. Update navigation.ts only for menu destinations. Keep the page URL and backend URL independent.

```tsx
import RecordList from "@/components/Shared/RecordList/RecordList"
import "./Example.css"

export default function Example() {
  return <RecordList kind="customers" className="example" filter="is_active" choices={["true", "false"]} />
}
```

## Add a component

Use components/Customers/CustomerNote/CustomerNote.tsx and CustomerNote.css for a customer-only view. Move genuine reuse to Shared. Layout contains Sidebar, Navbar, AppBackground and the responsive shell. Use the same naming convention everywhere.

```tsx
import "./CustomerNote.css"
export function CustomerNote({ text }: { text: string }) {
  return <p className="customer-note">{text}</p>
}
```

## Types, APIs and language

Declare shared types in types/models.ts. For example, add `export type CustomerSummary = { id: string; full_name: string }`. Import that type into the relevant API module. Reuse recordPath and api from axios.ts. A typed read can use `api.get<CustomerSummary>(recordPath("customers", id), { signal })`. For standard queries use useData with the same path to share caching and cancellation.

Add translated field names in locales/labels.ts. For a local message use `const t = useText()` and `t("حفظ", "Save")`. Global language initialization is in locales/i18n.ts. Check both directions and the narrow mobile layout.
