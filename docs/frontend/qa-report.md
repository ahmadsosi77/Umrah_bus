# WEB 00–11 verification

Verified the combined working tree against local Django with isolated PostgreSQL, in-memory mail, synthetic accounts, travelers and two generated PNG documents. Chrome was driven headlessly through Playwright. Temporary scripts, test media and the disposable database were removed and both servers stopped. No permanent test suite was added. Screenshots are stored outside Git at E:\PROJECTS\Bus-Web-Review\WEB-00-11.

## Observed results

- npm ci, lint, typecheck, build and audit succeeded. Audit returned zero known vulnerabilities. Node 22.15.1 generated transitive engine warnings. The main JS chunk exceeds 500 kB and the client-only build warns about library directives. Production output did not contain the development preview text or routes.
- Both staff dashboards loaded. The employee could not open employee management. Agent sign-in was blocked. Incorrect credentials returned 401. Logout redirected to login. Arabic and English sign-in, direction changes and language persistence on reload were exercised. Reload required sign-in.
- Forgot password and resend returned 202. Password change, verification and password reset returned 200. Login after reset succeeded. Links were generated locally by Django token generators. No external delivery test.
- Profile and company PATCH returned 200 for unchanged values. Canceling a dirty profile form prompted and returned to details. Employee creation, edit, deactivation and activation worked. Membership approval, suspension, reactivation and rejection with reason worked. Contract creation, edit, deactivation and activation worked.
- Customer creation, edit, archive, reactivation, search and second page worked. The first run exposed a null agent handling error. Fixed and reran. Opened customer passport tab and linked list, agent request link, request information, travelers, grouped documents and a standalone passport image.
- Chrome loaded a second synthetic image after keyboard navigation. The previous object URL was inaccessible. Zoom and rotation shortcuts were dispatched and Escape closed the viewer. The request screen uses the snapshot reference. Historical replacement after a later upload was not simulated.
- Dashboard page width matched 360, 390, 430, 768, 1024, 1280, 1366, 1440 and 1920 CSS pixel viewports across the runs. Desktop collapse and mobile drawer exercised. A long request ID caused 55px mobile overflow. After wrapping, measured zero overflow at 390px with the viewer open. One run timed out waiting for the dashboard during concurrent tooling. A separate rerun succeeded.

## Remaining coverage and limitations

No complete multi-company negative matrix, refresh expiry race, offline and throttling suite, exhaustive filter combinations, full English walkthrough, production hosting test, physical touch device, cross-browser, screen reader or fullscreen verification. Employee writes were not independently repeated. Native unload and explicit cancel protect dirty forms. Internal navigation can discard edits. Server messages may remain in the server language. The first page of customer passports is embedded with a link to the paginated filtered list. UUID references and additional lookup requests remain usability and performance limitations.

## Production build bytes

| Asset | Raw | gzip |
| --- | ---: | ---: |
| Entry JS | 580598 | 185382 |
| Auth | 113099 | 34745 |
| Dashboard | 2989 | 1341 |
| Records | 16788 | 6596 |
| Table | 58360 | 16536 |
| CSS | 20563 | 6348 |

Measured with Node zlib, excluding fonts and background. These are artifact sizes, not connection timings.

## Screenshot inventory

- 01-login-ar.png
- 02-login-en.png
- 03-forgot-password.png
- 04-reset-password.png
- 05-admin-dashboard.png
- 06-employee-dashboard.png
- 07-profile.png
- 08-company-settings.png
- 09-employees-list.png
- 10-employee-create.png
- 11-employee-details.png
- 12-agents-list.png
- 13-membership-requests.png
- 14-agent-details.png
- 15-contracts-list.png
- 16-contract-create.png
- 17-contract-details.png
- 18-customers-list.png
- 19-customer-details.png
- 20-travel-requests.png
- 21-travel-request-details.png
- 22-request-travelers.png
- 23-passports-list.png
- 24-passport-details.png
- 25-document-viewer.png
- 26-sidebar-collapsed.png
- 27-components-preview.png
- 28-login-mobile.png
- 29-admin-dashboard-mobile.png
- 30-employee-dashboard-mobile.png
- 31-travel-requests-mobile.png
- 32-document-viewer-mobile.png
- 33-dashboard-tablet.png
