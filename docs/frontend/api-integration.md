# Django integration

Paths below are relative to VITE_API_BASE_URL. Collections and details use GET. Detail URLs append the UUID and slash. Writes use POST for creation or actions and PATCH for editing.

| Base | Operations |
| --- | --- |
| users/ | POST login/, refresh/, logout/, forgot-password/, reset-password/, verify-email/, resend-verification/, change-password/. GET and PATCH me/ |
| companies/my-company/ | GET and PATCH |
| companies/employees/ | Collection, create, detail, edit, POST activate/ or deactivate/ on detail |
| companies/memberships/ | Collection, detail, POST approve/, reject/ with reason, suspend/ or reactivate/ on detail |
| contracts/ | Collection, create, detail, edit, POST activate/ or deactivate/ on detail |
| customers/ | Collection, create, detail, edit, POST archive/ or reactivate/ on detail |
| travel-requests/ | Collection, detail, GET :id/customers/ snapshot array |
| passports/ | Collection, detail, GET documents/:id/download/ as a blob |

Lists consume count, results, previous and next. Dashboard tiles use count. Filters include page, search, status, is_active, gender, agent_id, contract_id, departure_date, return_date or customer_id depending on resource. Free text stays in component state. Validation reads fields and message. Native inputs enforce required values, dates and email syntax. Server validation remains authoritative.

Login passes name and password, stores the JWT pair in module memory and checks me/ for an active staff role and company. Axios sends the access token. Concurrent 401s share one refresh with rotation and retry once. Session generations discard superseded refreshes. Failed refresh, password change and logout clear local session and query state. Logout attempts server revocation. Reload requires sign-in. Verification and reset pages consume uid and token and remove the query via history replacement. Hosting logs must redact incoming link secrets.

Document requests use bearer authentication and AbortController. PNG/JPEG responses become object URLs scoped to the mounted image. Switching, closing and leaving revoke them. Request views use the returned passport_document_id. Standalone passports use current_document_id. No client-side image persistence. Viewer shortcuts include +, -, 0, L/R (lowercase), f, m, arrows and Escape.
