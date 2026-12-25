# WEB 11.5 migration and regression record

Baseline cbb9804 had 28 staff and public URL patterns, two role homes on the same URL and three development URLs. Eight screen and layout modules plus ui.tsx, core.ts, data.ts, navigation.ts, utils.ts, App.tsx and main.tsx shared one 457-line style.css. There were 22 named visual functions excluding App, Routes and the render boundary. Axios and the query client lived in core.ts. The Vite Tailwind plugin generated utilities, theme variables and native element defaults. No generated shadcn UI primitive existed.

## Migration map

| Previous file in src | Current owner |
| --- | --- |
| Auth.tsx | Six account pages and Auth/AccountForm |
| Dashboard.tsx | AdminHome, EmployeeHome, Dashboard, Tile and Summary |
| Layout.tsx | Layout, Navbar and Sidebar |
| Preview.tsx | pages/Preview |
| Records.tsx and Details.tsx | Resource pages, RecordList, RecordDetails, RecordFields and CustomerPassports |
| Documents.tsx | Passports/Documents and ImagePanel |
| Table.tsx | Table, Value, CustomerName and ContractTitle |
| ui.tsx | Shared Button, Modal and Field, plus Layout branding, language, background and account layout |
| core.ts | api/axios.ts, api/account.ts, locales/i18n.ts and hooks/useText.ts |
| data.ts and navigation.ts | api/records.ts, api/passports.ts, hooks/useData.ts, locales/labels.ts, types/models.ts, routes/navigation.ts and utils/records.ts |
| style.css | Four global stylesheets, App.css and 54 co-located stylesheets |
| utils.ts | Removed unused class merge helper |
| App.tsx and main.tsx | Entry and boundary retained, route and session logic extracted |

[Full source tree and locked versions](architecture.md). All previous flat modules above except App and main were retired. Both original photographs were preserved. The web background asset is unchanged.

## Measured compliance

| Check | Result |
| --- | --- |
| Regular CSS pages | 30/30 including the shared preview |
| Regular CSS components | 24/24 |
| Total CSS files | 59 |
| Tailwind pages / components / shadcn files | 0 / 0 / 0 |
| @apply / CSS-in-JS / static inline styles | 0 / 0 / 0 |
| Runtime styles | 1 in Passports/ImagePanel for zoom dimensions and rotation |
| Features directories / broken imports | 0 / 0 |
| Regressions observed | 0 functional, 0 material visual |

Source inspection included static class strings, composed variants, style attributes, stylesheet imports, Vite config, manifests and the lock file. components.json retains the shadcn schema's tailwind metadata pointing to regular global CSS. It loads no utilities. Removed tailwindcss, @tailwindcss/vite, tailwind-merge, clsx and class-variance-authority. No new runtime package.

## Reproduction and results

Used native Windows, Node 22.15.1 and npm 10.9.2. Both versions passed lint, type checking and production bundling. Clean npm ci succeeded. npm audit reported zero vulnerabilities. hashery and hookified warn about Node versions before 22.18. Client library directive warnings and the large entry chunk remain. Development previews were absent in production output.

| Production output | Before bytes | After bytes |
| --- | ---: | ---: |
| Entry JavaScript | 580598 | 556398 |
| All JavaScript | 771834 | 755417 |
| All JavaScript gzip | 244600 | 243116 |
| All CSS | 20563 | 17834 |
| All CSS gzip | 6348 | 8496 |

Totals sum independent chunks using Node zlib. CSS gzip increased because individual page chunks compress independently. Fonts and photographs excluded.

Chrome used the same disposable local Django database, company, active staff, agents, 27 seeded customers, submitted request and two synthetic passport images for both runs. Captures precede mutation tests. Directories are E:\PROJECTS\Bus-Web-Review\WEB-11.5\Before and After. Dashboard pairs covered Arabic RTL and English LTR at 1920×1080, 1440×900, 1366×768, 1024×768, 768×1024, 390×844 and 360×800. Other screens used representative viewports. A baseline console 404 was observed. The new HTML declares an empty favicon. The final visual run logged no errors.

Compared 38 PNG pairs and inspected representative images. Corrected lost login spacing and native date padding. 36 pairs matched exactly. Five pixels differed on a single horizontal line of the customers capture, with no layout shift. The development-only rose swatch now renders its defined color instead of blank (1052 changed pixels). The production viewer and all dashboard viewport pairs matched.

Real browser checks covered staff login, invalid credentials, agent exclusion, logout, verification, resend, forgot, change, reset and login after reset. Shortened the access lifetime in a temporary isolated Django process only. Six concurrent 401s resulted in a single successful refresh and dashboard recovery. Employee access was denied to employees, agents, company settings and new contracts.

Executed profile and company PATCH with existing values, employee and contract create/edit/deactivate/activate, customer create/edit/archive/reactivate, membership approval, suspension, reactivation and rejection, search, second page, inactive contract filter and clearing. Opened request travelers, snapshot documents and standalone passports. Verified image zoom and rotation, arrow navigation, Escape and old URL revocation. Checked desktop collapse, mobile drawers, both role homes and development previews. Temporary scripts, database and media were removed.

Coverage is limited to Chromium with synthetic data. Physical devices, other browser engines, external mail delivery, exhaustive object authorization, every localized screen and production hosting remain unverified. Existing limitations in [backend gaps](backend-gaps.md) and the earlier [QA record](qa-report.md) remain unless explicitly retested above.
