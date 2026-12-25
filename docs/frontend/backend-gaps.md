# Integration limits and decisions

- Request traveler snapshots provide name, nationality and document references. They lack date of birth. Preserve history until the API supplies an immutable value. No customer-to-request filter is available for a reliable history tab.
- Agent references can be UUIDs. Passport lists filter by customer UUID. Related names and contract titles may require additional detail requests. Consider server-side display summaries and named lookup filters.
- Dashboard totals use paginated collections. Contract summaries show a first-page sample and end dates. No global near-expiry report or dedicated aggregate endpoint is assumed.
- Staff identity lacks a reliable company activation flag in the login summary. Django must enforce organization and object access. Review the desired reload policy before adding persistent authentication.
- This client provides read-only staff document and request access. Agent workflows, OCR and review decisions are outside this scope. Confirm desired future permissions separately.
- Owner review should cover the image crop, contrast, Arabic wording, employee visibility, and whether UUID filters should become searchable selectors.
