# Screens and access

Paths use browser history. Configure a fallback to index.html for deep links. Each :id is a UUID.

| Screens | Company administrator | Employee |
| --- | --- | --- |
| /login, /forgot-password, /reset-password, /verify-email, /resend-verification | Public before login | Same |
| /dashboard | Counts, pending memberships, contracts, recent requests, create shortcuts | Counts, submitted request search, recent work, shortcuts |
| /profile, /profile/change-password | View and edit self, change password | Same |
| /settings/company | View and edit company contact and descriptive fields | Denied |
| /employees, /employees/new, /employees/:id, /employees/:id/edit | List, create, view, edit, activate and deactivate | Denied |
| /agents, /agents/membership-requests, /agents/:id | List, pending queue, inspect, approve, reject with reason, suspend and reactivate | Denied |
| /contracts, /contracts/:id | Browse, inspect and toggle activation | Browse and inspect |
| /contracts/new, /contracts/:id/edit | Create and edit | Denied |
| /customers, /customers/new, /customers/:id, /customers/:id/edit | List, create, inspect personal details and passports, edit, archive and reactivate | Same within backend permissions |
| /travel-requests, /travel-requests/:id | Filter and inspect information, travelers and documents | Same |
| /passports, /passports/:id | Browse masked records and view accessible images | Same |
| /dev/template, /dev/components, /dev/auth-layout | Development previews only | Same |

The root redirects through the session guard. Unknown and forbidden paths show an inline state. Agent accounts have no operational workspace. The server makes the final authorization decision.
