# Product Acceptance and Adversarial Test Matrix

This matrix supplements feature-specific acceptance criteria. It is a planning checklist; it is evidence only after implementation and execution.

## Global tenant and authorization

Run relevant cases against at least two independent synthetic schools and users with distinct roles.

| Scenario | Expected result |
|---|---|
| Anonymous access to protected route | Denied |
| User without active school membership | Denied |
| User selects school outside membership set | Denied without data disclosure |
| User reads/updates/deletes Tenant B object by known ID | Denied; no mutation or existence leak |
| User tampers school ID in header/body/query/path | Ignored or rejected; server context unchanged |
| User revokes role without authority | Denied and audited |
| Membership revoked during session | Next protected operation denied according to revocation policy |
| Parallel requests for two schools reuse pooled DB connections | No context leakage |
| Counts, search, pagination, joins, exports and jobs | Same tenant/permission scope as detail endpoint |
| Runtime DB role attempts owner/bypass access | Denied |
| RLS context absent | Default-deny tenant-owned rows |

## Identity, accounts and guardians

Test session creation/rotation/expiry/revocation; secure cookies and CSRF; invitation tokens hashed at rest, purpose-bound, single-use, expiring and revocable; exactly one success under concurrent redemption; expired/revoked/used/wrong-recipient/wrong-purpose failures. Shared phone alone never merges guardians. One guardian can link multiple children; a child can have multiple distinct guardians. Existing guardian is linked without duplicate account/invitation. Student and guardian invitations remain distinct. Account Manager cannot grant arbitrary roles.

## Admission and lifecycle

Admission Officer submission is accepted/rejected by Account Manager without form re-entry. Acceptance creates student, admission number and links atomically. Admission number uniqueness is school-lifetime; cancellation, withdrawal, transfer and TC never free it. Concurrent acceptances cannot allocate the same number. Retries cannot duplicate students/invitations. TC excludes student from active rosters and future promotion while preserving academic, attendance, finance and document history.

## Academic structure and staffing

Principal assigns one primary class teacher per section per academic session. Reassignment retains history. Unauthorized teacher cannot access unassigned classes/subjects. School has one campus; no branch records/selectors/branch-level authorization. Staff role provisioning remains blocked until authority is resolved.

## Attendance

Multiple compatible devices map to canonical school-person identity. Duplicate/retried events are idempotent. Out-of-order, delayed, offline and replayed events follow the adapter contract. Device event is not official attendance until policy evaluation. Corrections preserve original event and actor/reason. Role/panel changes do not break identity mapping. Unsupported hardware is reported unsupported.

## Finance and payments

Use exact numeric/integer arithmetic. Replayed webhook creates one settlement and one ledger effect. Invalid signature, stale timestamp, wrong merchant/order or amount mismatch is rejected. Pending payment does not clear dues. Refund/reversal/chargeback/waiver/concession preserve history. Waiver affects eligibility only after ledger commit. Concurrent payment/refund/waiver cannot create inconsistent balance. Commission tests wait for approved eligible-transaction scope.

## Examinations and hall tickets

Room sitting has two compulsory classes and up to four additional classes; no more than six. Candidate count cannot exceed usable capacity. No student is assigned twice per sitting. Published seating is stable; authorized regeneration versions the plan and retains history. Timetable conflict is detected before publication. Hall-ticket generation and download fail while any applicable due is uncleared. The gate cannot be bypassed through another role, API route, batch job, stale cache, direct object URL or forged client flag. Committed waiver/settlement changes eligibility only after authoritative ledger state is visible.

## Results, promotion and exports

Marks entry is scoped to assigned subjects/classes and workflow state. Finalization is authorized and versioned under approved correction policy. Normal passers auto-promote once after finalization. Retrying promotion does not duplicate it. RE students remain in Principal decision queue with reason/history. TC students are excluded. ZIP export contains exactly one combined PDF and one student result per page. Export is private and authorized at creation and download.

## Library, HR and notifications

Library fines post through central Finance. HR confidential cases are not accessible to Accountant; only approved payroll inputs cross boundary. Notification state is provider-confirmed; queued/sent is not falsely displayed as delivered/read. Retries do not duplicate invitations or business operations. Provider callback signatures and replay are verified.

## Frontend and accessibility

Every production route maps to an inventory item or documented new screen. Every visible action has a real API contract and server authorization. Loading, empty, error, forbidden, validation and success states exist. Keyboard navigation, focus, labels, contrast and semantic controls are checked. Responsive layout is checked. No secret, role grant, fee eligibility or tenant boundary depends on client state. No prototype script/HTML ships as runtime.

## Evidence format

For each completed area retain test name and exact command; environment/version and synthetic fixture description; pass/fail output and CI link; migration version; security finding/resolution; skipped checks with reason and owner. A checklist tick is not a substitute for an executed test.
