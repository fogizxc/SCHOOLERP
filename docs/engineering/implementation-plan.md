# Implementation Roadmap

This plan is intentionally a dependency-aware sequence, not a giant big-bang build.

## Phase 0 — Repository and toolchain bootstrap
- Establish the chosen Node LTS and package manager versions.
- Create the minimal pnpm workspace with apps/web, apps/api, and only required shared packages.
- Enable strict TypeScript, lint, formatting, typecheck, test scripts, environment validation, and CI.
- Add Docker Compose for local PostgreSQL.
- Add migration and seed commands.
- Verify a clean clone can install, migrate, seed, test, and run.
- Keep dependencies minimal.

## Phase 1 — First code/test block: identity and tenant boundary
Follow docs/engineering/implementation-protocol.md and docs/engineering/first-implementation-block.md. Include the initial School Owner and Account Manager invitation activation flow and its single-use/expiry/recipient-binding tests in this block, not a later phase. Do not expand features until authentication, invitation, and cross-tenant tests are green.

## Phase 2 — Admissions and account provisioning
- School onboarding with only School Owner and Account Manager initial invitations.
- Admission Officer enquiry/application/document/assessment/decision/confirmation flow.
- Account Manager accepted-handover flow.
- Stable admission number generation.
- Parent/guardian identity deduplication and multi-child relationships.
- Secure, idempotent student/parent/leadership invitations and delivery status.

## Phase 3 — Student/staff master records
- Student lifecycle and class membership.
- Staff/employee records and HR-controlled onboarding.
- Role assignment through approved templates.
- Profile, document, archive, transfer, and withdrawal rules.

## Phase 4 — Attendance and biometric adapters
- Device integration contract and one reference adapter after hardware is selected.
- Device registry and credential handling.
- Person/device identity mapping.
- Raw event ingestion, deduplication, offline sync where supported, health checks.
- Policy calculation, corrections, reconciliation, audit.
- Do not claim support for unspecified device models.

## Phase 5 — Academic core
- Academic sessions, classes, sections, subjects, grading, calendar.
- Principal assigns one primary class teacher per section/session.
- Subject allocation and teacher workload.
- Timetable data model and constraints.

## Phase 6 — Examination and seating
- Exam setup and constraint-based timetable generation.
- Conflict reporting and Principal publication.
- Rooms with capacity and seat layout.
- Per sitting: two mandatory classes plus up to four optional classes.
- Capacity and time compatibility validation.
- Deterministic, stored shuffled seating plan with adjacency optimization.
- Version history and authorized regeneration.

## Phase 7 — Finance foundation
- Fee structures, invoices, installment schedules, payments, receipts, adjustments.
- Immutable payment/ledger history.
- Provider webhook verification and idempotency.
- Discounts, scholarships, waivers, refunds, chargebacks.
- Bank reconciliation and accounting reports.
- Keep commission calculation blocked until eligible transaction scope is approved.

## Phase 8 — Hall tickets
- One central fee-clearance eligibility service.
- Non-bypassable check during generation and download.
- Published timetable and seating version included.
- QR verification, reissue/version history, notifications.
- Automated tests prove no role or UI bypass exists.

## Phase 9 — Marks and results
- Subject teacher marks entry and validation.
- Moderation, missing-mark checks, approval and finalization.
- Exact result calculations.
- Async generation of class ZIP containing a single combined PDF, one student per page.
- Private object storage, versioning, authorized download.
- No separate bulk PDF button.

## Phase 10 — Promotion and TC
- Automatically promote eligible passing students after result finalization.
- Idempotent job and reconciliation.
- Principal RE queue and manual promote/retain decisions with reasons.
- Principal TC generation/issuance; no mandatory School Owner countersign.
- Atomic removal from active rosters and future promotion; preserve history.

## Phase 11 — HR and payroll
- Recruitment/onboarding, employee records, documents.
- Staff attendance view and leave/shift administration.
- Salary structure and payroll preparation by HR.
- Approval and financial processing by Accountant.
- Payroll audit and reconciliation.

## Phase 12 — Library and supporting modules
- Catalogue, copies, inventory, issue/return/reservation.
- Fines through Finance Engine.
- Digital library access control.
- Communication, notifications, document management, reporting, support.

## Phase 13 — Frontend integration
- Generate and commit the canonical 283-row inventory manifest before mapping any production routes.
- Map every reference to an implemented React route or an explicitly approved duplicate/deferred status.
- Implement shared layout and components.
- Integrate each page with real OpenAPI contracts.
- Replace sample data with real states.
- Implement loading, empty, error, success, forbidden, and retry states.
- Preserve the Stitch direction while improving usability when justified.

## Phase 14 — Full quality and security release gates
- Full automated test matrix.
- Tenant-isolation and permission matrix tests.
- DAST against an authorized staging deployment.
- Independent penetration test before production.
- Load, backup/restore, disaster-recovery and operational-readiness checks.
- Resolve all critical/high findings before launch.

## Release philosophy

Do not wait until the end to test. Every vertical slice must pass its gates before the next risky slice is built. No production launch based solely on the completion of this roadmap.
