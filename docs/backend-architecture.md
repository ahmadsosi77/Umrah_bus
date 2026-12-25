# Backend architecture

## Runtime and apps

The project is a single Django 5.2 application using Django REST Framework, native PostgreSQL, SimpleJWT, Django Admin, and drf-spectacular. Settings are centralized in `umrah_backend/umrah_backend/settings.py`; APIs use UUID identifiers and page-number pagination (25 items by default).

| App | Responsibility |
| --- | --- |
| `api` | Request ID middleware and the shared error response handler. |
| `users` | UUID user model, account authentication, profile and password workflows, and role permissions. |
| `companies` | Companies, one-company staff assignments, agent memberships, employees, and membership actions. |
| `contracts` | Company-owned contracts and date eligibility. |
| `customers` | Company-owned traveler records and agent ownership. |
| `travel_requests` | Draft/submitted group requests, explicit traveler links, request numbers, and submission snapshots. |
| `passports` | Passport records, versioned passport images, private storage, and authorized download. |

## Relationships

```text
User --1:1--> CompanyStaff --N:1--> Company
User --1:N--> AgentMembership --N:1--> Company
Company --1:N--> Contract
Company --1:N--> Customer <--optional owner-- User(agent)
Company --1:N--> Passport --N:1--> Customer
Passport --1:N--> PassportDocument
Company --1:N--> TravelRequest --N:1--> User(agent)
TravelRequest --1:N--> TravelRequestCustomer --N:1--> Customer
TravelRequestCustomer --optional--> Passport and exact PassportDocument version
```

Important constraints and indexes:

- `Company.code` is unique.
- `CompanyStaff.user` is one-to-one, so a staff account belongs to at most one company.
- `(AgentMembership.company, agent)` is unique. Membership status is `pending`, `approved`, `rejected`, or `suspended`.
- `(Contract.company, contract_number)` is unique; company and active/end date are indexed.
- Customer names and phone numbers are not unique. Customers have company/agent active and company active indexes.
- Passport identifiers are unique by company, issuing country, and non-empty normalized passport number. Company/customer is indexed.
- `(TravelRequestCustomer.travel_request, customer)` is unique. Request numbers are UUID-derived, globally unique, and not based on row counts.
- Important historical relations use `PROTECT`; there is no physical delete API for customers, passports, requests, or contracts.

## Roles and company isolation

Business roles remain `admin`, `agent`, and `user`. A platform administrator is identified by Django `is_superuser`; that flag alone does not grant ordinary business API access. A company administrator and employee resolve their company through their `CompanyStaff` row. Agents resolve each company through an active `approved` membership. Membership status is checked from PostgreSQL on each scoped request, not stored as authority in JWT claims.

Company and ownership scope is applied to list and detail querysets, create operations, nested customer/passport links, and document download. Inaccessible objects generally return 404. Deactivated companies and inactive staff accounts lose operational access while historical rows remain. Agents can access only their own customer records and requests in approved companies.

## Membership lifecycle

Agents request membership. Company administrators may approve or reject pending requests, suspend approved memberships, and reactivate suspended memberships. Agents can withdraw pending requests and reapply after rejection. A unique company/agent constraint prevents duplicate membership rows. Actions use explicit routes and lock rows during state changes. Suspension affects only that company.

## Request lifecycle and snapshots

Only `draft` and `submitted` are operational statuses. Agents can edit an owned draft, attach or remove travelers, upload/assign passport documents, then submit. Submission locks the request and its traveler/document rows, rechecks active approved membership, contract activity/date coverage, travel dates, at least one traveler, passport dates supplied, and one stored passport image for every traveler. The transaction records a snapshot of traveler and passport fields and the exact passport document UUID. Submitted request fields, traveler links, and attached document references cannot be changed through these APIs. Approval/review/rejection/correction/Nusuk transitions are not implemented.

## Passport ownership and files

`Passport` records belong to a company and one customer. A customer can have more than one passport record over time; passport identifiers are normalized to uppercase. `PassportDocument` rows preserve image versions. Request traveler links point to the specific document used for that submission, so later passport renewal does not replace historical references.

Images are limited to JPEG/JPG and PNG, verified from file content, size-limited (8 MiB by default), dimension-limited (40 million pixels by default), re-encoded to remove EXIF metadata, and stored with random names below `PRIVATE_STORAGE_ROOT`. This directory is separate from `MEDIA_ROOT` and is not served as a public URL. Download is streamed only after role, company, membership, and ownership checks, with private no-store headers. The API never returns a filesystem path or storage URL.

## Provisional assumptions

- The application stores one Unicode `Customer.full_name`; it accepts Arabic or English text. Separate Arabic and English name fields were omitted to avoid duplicating an unsourced name.
- A contract must be active, not expired, and cover the full requested departure/return period at submission.
- A supplied passport issue date cannot be in the future, and a supplied expiry date must reach the departure date. No six-month validity rule is imposed.
- One upload call maps one image to one request traveler using an explicit traveler UUID. A client uploads several travelers by repeating that call; filenames are never used for matching.
- Email verification is required before login. In development, the console email backend prints verification and setup/reset links locally. Production must use an environment-configured SMTP backend and frontend URL.
- Rejected memberships may be reapplied; pending requests are withdrawn by deleting only that pending membership row. No `withdrawn` status is stored.

These are implementation assumptions for owner review, not government or commercial policy claims.
