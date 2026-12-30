# Module Boundaries and Integration Contracts

This document defines responsibility boundaries. It intentionally does not prescribe a complete database schema or invent unresolved business rules. The domain map, approved invariants, permission model and ADRs remain authoritative.

## Architecture shape

Use a modular monolith: one deployable API and one frontend application, with explicit internal module boundaries. Modules may share PostgreSQL but must not bypass another module's domain services or write directly to its tables without an explicit contract.

Each module owns its domain rules/application services, tables and migrations, authorization requirements, API contracts and validation, audit events, and unit/integration tests. Cross-module interaction uses typed in-process application-service interfaces. Use database transactions for invariants spanning modules. Do not introduce an event bus or distributed workflow engine without an ADR and demonstrated need.

## Module catalogue

| Module | Owns | Boundary |
|---|---|---|
| Identity & Sessions | Global identity, credential verification via selected auth library, sessions and revocation | Not school-owned student/person profiles or client-selected tenant authority |
| Tenancy & Membership | School tenant, active memberships and tenant context | Not UI role labels as authorization |
| Authorization | Panel role templates, assignments and resource/action policies | Not arbitrary client-supplied role strings |
| School Setup | School profile, academic configuration, classes, sections, subjects, rooms and settings | One campus per school; no branch hierarchy |
| Admissions | Enquiries, applications and admission handoff | No re-entry of submitted form data; no duplicate guardian identities |
| People & Student Lifecycle | Student/staff profiles, guardian identities/links, admission numbers and lifecycle | Never reuse school-lifetime admission numbers or destroy history |
| Attendance | Canonical attendance events, policy evaluation, corrections, device registry/adapters | Device output is not final attendance without policy evaluation |
| Finance | Fee plans/heads, charges, receipts, ledger, waivers, refunds and reconciliation | No floating point, mutable financial history or shadow ledger |
| Payments | Provider adapter, webhook verification and settlement state | Browser callback/initiation alone is not settlement proof |
| Examinations | Exams, timetable, room sittings, seating versions and hall-ticket eligibility | No independent fee truth or role-based fee-gate override |
| Results & Promotion | Marks, moderation, finalization, grade calculations, promotion and RE decisions | Normal passers auto-promote; no duplicate promotion |
| Library | Catalogue, circulation, inventory and fines | Fines/payment through central Finance |
| HR & Payroll Preparation | Employee records, recruitment, leave, payroll inputs and approvals | Accountant does not access confidential HR case files |
| Notifications | Provider adapters, templates, attempts and provider-confirmed status | Queued/sent is not falsely reported as delivered/read |
| Reporting & Exports | Tenant-scoped read models, report jobs and private file delivery | No cross-tenant aggregation or public export URLs |
| Audit | Append-oriented security/business audit and authorized views | Never store credentials, tokens or unnecessary sensitive payloads |

This catalogue describes internal modules, not extra user-facing panels. Exactly 12 panels exist.

## Required cross-module contracts

### Identity → tenancy → authorization
Authenticate the session with the selected maintained auth library; resolve user from server-side session; resolve active school membership; resolve role assignments and permissions; establish tenant context for the current database transaction; execute a resource-scoped operation; audit sensitive actions. A client-supplied school ID is a selector, not proof of membership. Reject stale/revoked membership and never accept role claims from client headers, cookies, query, body or local storage.

### Admissions → people → invitations
Admission Officer submits the application. Account Manager accepts without re-entry. Acceptance creates the student and reserves the next never-reused school admission number in one transaction. Resolve guardians using real-person identity evidence and explicit linking; shared phone number alone is not sufficient to merge people. Existing guardians are linked, not duplicated. Student and guardian invitations are distinct. Tokens are high entropy, hashed at rest, single-use, expiring, purpose-bound and revocable.

### Attendance → people
Attendance uses canonical school-person identity and a school-owned device mapping. Adapters normalize source events but cannot assign final policy outcomes. Duplicate source event IDs and retries are idempotent. Do not centralize biometric templates by default.

### Payments → finance → hall tickets
A browser redirect is not settlement proof. Verify provider signatures and server-to-server status where supported. Record confirmed settlement idempotently. Finance ledger is authoritative. Hall-ticket generation and every download re-check eligibility against committed ledger state; no cached or client clearance flag is authoritative. A waiver changes eligibility only after its ledger posting commits.

### Results → promotion → student lifecycle
Only a finalized approved result set triggers normal pass promotion. Promotion is idempotent and transactionally guarded. RE cases remain Principal decisions with reason/history. TC issuance removes active status and excludes future promotion but retains historical records. Admission numbers are never reused.

### Reports and exports
Every export is an authorized tenant-scoped job. Re-check permission and tenant at job creation and download. Store outputs in private object storage; use short-lived signed URLs only after authorization. Do not put student names, marks, fees or tokens in object keys/logs. Result bulk export is ZIP-only with one combined PDF and one student per page.

## API contract requirements

- Typed request/response schemas and a consistent error envelope.
- Validate path, query, body, headers and uploaded files at the boundary.
- Reject unknown fields for sensitive mutation endpoints unless a compatibility policy exists.
- Use opaque stable IDs; sequential database IDs are not authorization.
- Apply tenant and permission filters before pagination and counts.
- Use idempotency keys for payments, webhooks, invitations, bulk operations and async job creation.
- Do not expose exception messages, SQL, stack traces, storage keys, tokens or provider secrets.
- Use response DTOs rather than serializing ORM entities.
- Keep OpenAPI/spec and implementation schemas synchronized and tested.

## Data and transaction requirements

Use PostgreSQL constraints for uniqueness and referential integrity. Use numeric or integer minor units for money, never binary floating point. Use explicit transactions for multi-row state changes. Use optimistic concurrency/version checks where stale updates are harmful. Preserve append-only ledger and state-transition history. Do not use soft-delete as a substitute for an approved retention/erasure policy.
