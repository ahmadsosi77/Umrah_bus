# API reference

All endpoints are under the local backend origin. Business APIs require `Authorization: Bearer <access token>` unless stated otherwise. UUIDs identify records. Dates use `YYYY-MM-DD`; timestamps are ISO 8601. List endpoints use `?page=N` and return `count`, `next`, `previous`, and `results`.

Success responses are direct JSON data (or 204 with no body). Errors use the shared shape:

```json
{"success":false,"code":"VALIDATION_ERROR","message":"Invalid input.","fields":{"field":["...Arabic validation message..."]},"request_id":"..."}
```

## Authentication and account

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| POST | `/api/users/register/` | Public, throttled | Register an agent only; role and privilege fields are rejected. Sends email verification. |
| POST | `/api/users/login/` | Public, throttled | Login by `name`; returns SimpleJWT access and refresh tokens after email verification. |
| POST | `/api/users/refresh/` | Public with refresh token, throttled | Rotate refresh token and blacklist the old token. |
| POST | `/api/users/logout/` | Authenticated | Blacklist the supplied refresh token after checking ownership. |
| GET, PATCH | `/api/users/me/` | Any authenticated active user | Read account/company relationship or update permitted profile fields. |
| POST | `/api/users/change-password/` | Authenticated | Change password using current password; revokes outstanding refresh tokens. |
| POST | `/api/users/forgot-password/` | Public, throttled | Request recovery; response does not reveal account existence. |
| POST | `/api/users/reset-password/` | Public, throttled | Use the expiring, single-use recovery token. |
| POST | `/api/users/verify-email/` | Public, throttled | Verify the registration email. |
| POST | `/api/users/resend-verification/` | Public, throttled | Resend verification without account enumeration. |

## Companies, memberships, and employees

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/api/companies/` | Authenticated | Safe active-company discovery for agents; staff see only their company. |
| GET | `/api/companies/{id}/` | Authenticated | Safe company summary inside permitted scope. |
| GET, PATCH | `/api/companies/my-company/` | Company admin | Read/update own company fields. |
| GET | `/api/companies/my-memberships/` | Agent | List own memberships and rejection reasons. |
| POST | `/api/companies/{id}/join/` | Agent | Request membership. |
| GET | `/api/companies/memberships/` | Company admin | List own company membership rows; status/search filters are supported. |
| GET | `/api/companies/memberships/{id}/` | Company admin | View a scoped membership. |
| POST | `/api/companies/memberships/{id}/approve/` | Company admin | Approve pending request. |
| POST | `/api/companies/memberships/{id}/reject/` | Company admin | Reject pending request; accepts `reason`. |
| POST | `/api/companies/memberships/{id}/suspend/` | Company admin | Suspend approved membership. |
| POST | `/api/companies/memberships/{id}/reactivate/` | Company admin | Reactivate suspended membership. |
| POST | `/api/companies/memberships/{id}/withdraw/` | Owning agent | Withdraw pending request. |
| GET, POST | `/api/companies/employees/` | Company admin | List/search/filter employees or create one with role `user`. |
| GET, PATCH | `/api/companies/employees/{id}/` | Company admin | Read/update permitted employee profile fields. |
| POST | `/api/companies/employees/{id}/activate/` | Company admin | Activate employee. |
| POST | `/api/companies/employees/{id}/deactivate/` | Company admin | Deactivate employee, make password unusable, and revoke refresh tokens. |

## Contracts

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET, POST | `/api/contracts/` | Company admin: read/create; employee: read; agent: read eligible company contracts | Company-scoped contracts. Supports `search`, `is_active` for staff, and `departure_date`/`return_date`. |
| GET | `/api/contracts/available/?company_id={uuid}` | Agent or company staff | Active, non-expired contracts eligible for selected company and dates. |
| GET, PATCH | `/api/contracts/{id}/` | Company admin: read/update; employee: read; agent: read scoped active contract | Agent responses omit internal notes. |
| POST | `/api/contracts/{id}/activate/` | Company admin | Activate contract. |
| POST | `/api/contracts/{id}/deactivate/` | Company admin | Deactivate contract without removing historical references. |

## Customers

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET, POST | `/api/customers/` | Agent: own records with approved `company_id`; staff: own company | List/create customers. Filters: `company_id` (agent), `search`, `is_active`, `gender`. |
| GET, PATCH | `/api/customers/{id}/` | Owning agent or company staff | Read/update customer fields; company/owner cannot be reassigned. |
| POST | `/api/customers/{id}/archive/` | Owning agent or company staff | Soft archive. |
| POST | `/api/customers/{id}/reactivate/` | Owning agent or company staff | Reactivate. |

`full_name` is Unicode text. Optional fields include nationality, birth date, gender, phone, email, and notes. Future birth dates are rejected. No global phone or name uniqueness is applied.

## Travel requests

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET, POST | `/api/travel-requests/` | Agent: own requests; staff: own company requests. Create is agent-only. | Create incomplete draft or list scoped requests. Filters: `company_id` (agent), `agent_id` (staff), `status`, `contract_id`, `departure_date`, `return_date`, `search` (request number). |
| GET, PATCH | `/api/travel-requests/{id}/` | Owning agent or company staff; patch is owning agent on draft only | Read request or update draft fields. |
| GET, POST | `/api/travel-requests/{id}/customers/` | Owning agent on draft; scoped staff may read | List request travelers or add `{ "customer_id": "uuid" }`. Duplicate travelers are rejected. |
| DELETE | `/api/travel-requests/{id}/customers/{customer_id}/` | Owning agent on draft | Remove a traveler from draft. |
| POST | `/api/travel-requests/{id}/passports/upload/` | Owning agent on draft | Multipart upload and explicit traveler mapping. |
| POST | `/api/travel-requests/{id}/passports/assign/` | Owning agent on draft | Assign existing `{ "traveler_id", "passport_id", "document_id" }`. |
| POST | `/api/travel-requests/{id}/submit/` | Owning agent | Atomically validate and submit. Requires contract/date coverage, one traveler, and a stored passport document per traveler. |

Example draft:

```json
{"company_id":"11111111-1111-4111-8111-111111111111","contract_id":null,"departure_date":null,"return_date":null,"hotel_name":"","notes":""}
```

The server generates a unique `UB-<UUID>` request number. Clients cannot set status, owner, request number, or company after creation.

## Passports and private documents

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET, POST | `/api/passports/` | Agent: own traveler passports in approved company; staff: own company | List or create passport information. `customer_id` is required on create; agent create also requires `company_id`. |
| GET, PATCH | `/api/passports/{id}/` | Owning agent or company staff | Read/update passport data unless attached to submitted request. |
| POST | `/api/passports/{id}/documents/` | Owning agent or company staff | Add a new image version to a passport. |
| GET | `/api/passports/documents/{id}/` | Owning agent or company staff | Read document metadata, including relative authorized `download_url`. |
| GET | `/api/passports/documents/{id}/download/` | Owning agent or company staff | Authenticated binary download with private no-store headers. |
| POST | `/api/passports/documents/{id}/replace/` | Owning agent or company staff | Create a replacement version and update draft references; submitted references are immutable. |
| DELETE | `/api/passports/documents/{id}/` | Owning agent or company staff | Delete only when no submitted request references it. |

Multipart request upload example (repeat once per traveler):

```text
POST /api/travel-requests/{request_id}/passports/upload/
Content-Type: multipart/form-data

traveler_id=<customer UUID>
passport_number=AB123456
issuing_country=SY
issue_date=2020-01-01
expiry_date=2030-01-01
image=<JPG or PNG file>
```

The image is verified, limited to 8 MiB and 40 million pixels by default, and re-encoded without EXIF. Oversize uploads return 413. No public file URL or filesystem path is returned.

## Reference endpoints

- `GET /api/schema/` returns OpenAPI; `GET /api/docs/` serves Swagger UI.
- Django Admin is `/admin/` and requires a platform superuser.
- All endpoints use trailing slashes. No `/v1/` prefix is used.
