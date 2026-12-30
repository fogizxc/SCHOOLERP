# API Contract and Frontend Integration Standards

## 1. API style

- Use a versioned REST API and generate OpenAPI from the same validated schemas used by request handlers.
- Keep route handlers thin. Domain rules belong in domain/application services.
- Shared request/response schemas generate frontend types. Do not maintain separate handwritten duplicate types.
- Use strict input validation on params, query strings, headers and request bodies.
- Use a stable JSON error envelope with machine-readable error code, safe user-facing message, optional field errors and correlation ID.
- Never expose stack traces, SQL details, secrets or sensitive records in error responses.
- Use consistent pagination and sorting; impose maximum page sizes and safe filter allowlists.

The exact route prefix and schema library are technical decisions to validate in the initial toolchain spike and record in ADR-0001.

## 2. Authentication and tenant resolution

- Authenticate the caller using the selected maintained authentication library.
- Resolve the active school from authenticated server-side membership.
- A client-provided school ID may be used only as a selector among already authorized memberships; it must never establish authorization.
- Never trust a tenant header, URL segment or body field without checking membership and resource ownership.
- Establish tenant context within the same database transaction as tenant-scoped queries.
- Re-check authorization for sensitive writes inside the domain operation.

## 3. Authorization

Every protected endpoint defines:
- Required capability.
- Permitted role templates.
- Resource relationship rules.
- School/tenant ownership.
- Allowed data fields.
- Required workflow state and approval authority.
- Audit requirements.

UI route guards and hidden buttons are convenience only. The API is authoritative.

## 4. Idempotency and concurrency

Require idempotency protection for:
- Payment initiation and provider webhook processing.
- Admission handover acceptance and admission number generation.
- Invitation creation, delivery queueing and retries.
- Attendance device event ingestion.
- Promotion job execution.
- Seating-plan generation/publication.
- Result-export job creation.
- Refund and reversal actions.

Use database unique constraints and transactional state changes as the source of truth. Do not rely on frontend button disabling.

## 5. Background work

Long-running tasks such as report generation, ZIP/PDF generation, message delivery and device sync should be queued through the selected minimal background-job mechanism.

A job record must include:
- Job type and version.
- School/tenant context.
- Safe input/reference IDs, not uncontrolled arbitrary payloads.
- Idempotency key.
- State, attempt count and next retry time.
- Creation/completion timestamps.
- Correlation/audit identifiers.

Workers must revalidate tenant ownership and current eligibility before acting. Do not return a user-facing success response before the authoritative job/transaction is accepted.

## 6. Files and downloads

- Store student documents, report ZIPs/PDFs and private exports in private object storage.
- Authorize every upload and download against the current user, school, resource relationship and workflow state.
- Use random object keys; do not expose admission numbers or other PII in storage paths.
- Return a short-lived signed URL or stream the file through an authorized API.
- Hall-ticket download must re-check fee clearance even if a prior ticket record exists.
- Result ZIP download must re-check the requesting teacher's class/result scope.
- Validate upload type, size and content. Prevent path traversal and archive extraction abuse.

## 7. Webhooks and external integrations

- Verify provider signatures before accepting callbacks.
- Persist a provider event ID and enforce idempotency.
- Handle duplicate and out-of-order delivery.
- Apply timeouts and bounded retries.
- Keep provider adapters isolated from domain rules.
- Store school BYOK tokens encrypted and never return plaintext after save.
- Provider callback status, including message delivered/read state, must not be invented by the application.

## 8. Frontend screen integration

- Generate the canonical screen manifest from docs/audit/source-screen-inventory.csv.gz and the 283 committed code.html files; the original full ZIP and screenshots are not required. This supersedes the older full-ZIP-import prerequisite.
- Give each screen a stable screen ID and production route.
- Rebuild the exported HTML as React application screens using shared layout/components and real OpenAPI contracts.
- Do not serve prototype HTML as the production application.
- Normalize all prototype links through the screen manifest; exported relative links do not match the ZIP folder layout.
- Map every visible control to a real API action or an explicit disabled/unavailable state.
- All pages require loading, empty, validation, success, failure/retry and forbidden states as relevant.
- Preserve the approved pale blue-grey, white-surface, deep-navy design language while allowing evidence-based usability refinements.
- Implement and review laptop, tablet and mobile layouts; desktop screenshots alone do not prove responsive quality.
- Use accessible semantic controls, keyboard support, focus management and sufficient contrast.

## 9. Error and observability contract

- Every request receives a correlation ID.
- Structured logs include operation, actor reference, school reference, safe resource ID and outcome.
- Never log passwords, session tokens, invitation tokens, provider tokens, payment credentials, raw biometrics or unnecessary student PII.
- Metrics should cover latency, error rates, job backlog, payment reconciliation, message delivery failures, device sync lag and authorization denials.
- Logs are operational evidence, not a replacement for immutable domain audit events.

## 10. Contract completion

An API operation is complete only when the OpenAPI contract, validation, authorization, domain rule, persistence, audit, error behavior, integration tests and frontend usage are all present.
