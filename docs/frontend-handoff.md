# Frontend handoff

This handoff reflects implemented APIs only. API origin, CORS origins, and frontend links are configured with environment variables. Swagger is available at `/api/docs/` in development; the raw schema is `/api/schema/`.

## Authentication initialization

1. Register an agent with `name`, `full_name`, `email`, `phone`, `password`, and `password_confirm`. Registration rejects role, staff, superuser, and permission fields.
2. In local development, read the verification link from the Django console and submit its `uid` and `token` to `/api/users/verify-email/`. Production links use `FRONTEND_BASE_URL` and SMTP settings.
3. Login with `name` and `password`. Keep access and refresh tokens in the client’s protected token storage; never put tokens in URLs or logs.
4. Send `Authorization: Bearer <access>` on API calls. Access lifetime is 10 minutes. On expiry, call `/api/users/refresh/`, replace both tokens with the response, and retry once. Refresh lifetime is one day and rotation blacklists the old refresh token.
5. On logout, send the current refresh token to `/api/users/logout/`. Password change/reset revokes outstanding refresh tokens. Already-issued access tokens can remain valid until their 10-minute expiry; user deactivation is also checked for authentication.
6. Call `/api/users/me/` at startup. `company_relationship.kind` is `staff` or `agent`; staff gets one company summary and agents get membership summaries. Membership scope is still checked server-side on every operation.

Errors have `success`, `code`, `message`, `fields`, and `request_id`. Treat `code` as machine-readable and display field messages next to inputs. 401 means authenticate/refresh; 403 means authenticated but forbidden; 404 intentionally hides inaccessible records; 409 reports conflicts; 413 means upload too large; 429 means throttled.

## Role-based screens

| Role | Frontend areas supported by current API |
| --- | --- |
| Company administrator (`admin` plus `CompanyStaff`) | Company details, employees, membership decisions, contracts, customers, requests, passport metadata and authorized downloads. |
| Employee (`user` plus `CompanyStaff`) | Read company contracts and requests; manage permitted company customers; read passport metadata and download authorized documents. Passport data and documents are read-only. Employee review/approval workflows are absent. |
| Agent (`agent`) | Company discovery, membership requests, eligible contracts, own customers/passports, own drafts/submissions, document uploads, and own request tracking. |
| Platform superuser | Django Admin only for platform management; do not infer business API access from `is_superuser`. |

## Company and membership flow

- Agents load `/api/companies/`, inspect safe company summaries, and send `POST /api/companies/{id}/join/`.
- Agents read membership state at `/api/companies/my-memberships/`. Only `approved` membership unlocks company operations; a suspended membership blocks that company while leaving other companies unaffected.
- Company admins use `/api/companies/memberships/?status=pending` and explicit approve/reject/suspend/reactivate actions. Rejection accepts `reason`.
- Agents must choose a company for customer, contract-availability, and request creation flows. Avoid caching approval as durable authority; server-side membership may change.

## Contract and customer forms

Contract fields are `contract_number`, `title`, `start_date`, `end_date`, and `notes` (notes are not returned to agents). Dates must be ordered. Use `/api/contracts/available/?company_id=...&departure_date=YYYY-MM-DD&return_date=YYYY-MM-DD` before selecting a new request contract. Contract dates must cover the complete travel period.

Customer fields are `full_name`, `nationality`, `date_of_birth`, `gender`, `phone`, `email`, and `notes`. Gender values are `female`, `male`, and `unspecified`; the field can be blank. Names accept Arabic and English in one Unicode field. Customer creation is company-scoped; agents see/search only their own customers. Archiving is reversible, and linked history is preserved.

## Request and passport flow

1. Agent creates a draft with `company_id`; all travel fields may be incomplete.
2. Add each existing permitted customer with `/api/travel-requests/{id}/customers/`. Duplicate customer assignment is rejected. Remove a traveler with the nested DELETE route while the request remains a draft.
3. Save contract, departure/return dates, hotel, and notes with PATCH. The request number is server-generated.
4. Upload one image per traveler using multipart `traveler_id` plus `image` at `/passports/upload/`. Include optional passport number, issuing country, nationality, issue date, and expiry date. The endpoint creates a passport/document version and attaches that exact version to the matching request traveler. To reuse an existing passport/document pair, use `/passports/assign/` with `traveler_id`, `passport_id`, and `document_id`.
5. A request needs an active eligible contract covering the travel range, valid travel dates, at least one traveler, and a stored document for every traveler. Supplied issue dates cannot be future; supplied expiry dates must reach departure. No six-month rule is applied.
6. Submit once with `/submit/`. Successful response status is `submitted`; it contains `submission_readiness`. Submitted request fields, traveler links, and document references are immutable. Company staff can then view the request; approval/review decisions are not implemented.
7. Download passport images only via each document’s `download_url`, using the bearer token. The server scopes every download. Do not build a public static/media link or cache the image in a shared cache.

Passport upload rules: JPEG/JPG and PNG only, actual image content validated, default maximum 8 MiB and 40 million decoded pixels, no PDF, and no OCR requirement. The upload call is repeated for each traveler; the `traveler_id` mapping is explicit and filenames do not affect assignment.

## Pagination, filters, and statuses

Lists use page-number pagination (`page`, default page size 25). Relevant filters include `search`, `is_active`, `gender`, `status`, `contract_id`, `agent_id`, and dates as listed in the API reference. Membership values: `pending`, `approved`, `rejected`, `suspended`. Request values: `draft`, `submitted`. Customer gender values: `female`, `male`, `unspecified`. Status strings are stable API values; Arabic labels are included in schema/model choices where available.

## Not available in this milestone

There is no employee review, request approval/rejection/correction, Nusuk integration, OCR, MRZ parsing, analytics, payments, notifications subsystem, React or Flutter UI, or production deployment. Do not present these actions as available in navigation.

## Integration limitations to review

- Email delivery outside development needs configured SMTP and a real frontend verification/reset route.
- Passport upload maps one file per request call. There is no bulk multipart array endpoint.
- Customer name is a single multilingual field; the owner may later choose separate Arabic/English fields.
- Document binary access uses authenticated same-origin requests; direct browser `<img>` use requires a fetch with Authorization or an authenticated blob URL lifecycle.
- Employee operational permissions are intentionally read-focused outside company customer management; employee workflow decisions are deferred.
