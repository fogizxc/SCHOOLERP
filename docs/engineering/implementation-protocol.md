# Implementation Protocol — Code and Test Every Block

This document defines how Opus 5.6 should execute the project. It is intentionally test-first and incremental.

## Required unit of delivery

A delivery block is one vertical behavior that can be demonstrated and tested end-to-end, for example:
- create school + invite School Owner;
- activate invitation + establish session;
- assign membership + enforce tenant RLS;
- submit admission + accept handover;
- record payment + update fee-clearance eligibility.

Do not treat a large folder, a UI page, or a set of disconnected endpoints as a completed block.

## RED → GREEN → REFACTOR → VERIFY

For every block:

1. **Understand:** Read the relevant approved invariant, workflow, permission, schema, and current code.
2. **Specify:** Write concise acceptance criteria and edge cases.
3. **RED:** Add a failing test first. Run it and confirm it fails for the intended reason.
4. **GREEN:** Implement the smallest complete code that passes the test.
5. **REFACTOR:** Remove duplication and simplify without weakening validation or security.
6. **Verify:** Run focused tests, relevant integration tests, migrations, typecheck, lint, static security checks, and the impacted browser flow.
7. **Review:** Inspect the whole diff and ask a fresh reviewer/agent to check correctness, security, data loss, and missing tests when the harness supports it.
8. **Document:** Update API contracts, workflow docs, permission matrix, and ADRs.
9. **Commit:** One coherent commit per block.

A test that was not run is not a passing test. Capture command and result in the implementation log.

## First block — tenant-safe identity foundation

The first application code block must include:

- Project bootstrap and CI that run on clean checkout.
- PostgreSQL migration baseline.
- School/tenant model.
- User identity and school-membership model.
- Approved role-template/membership model (no arbitrary Account Manager privilege grants).
- Invitation activation and initial session/auth integration using the chosen maintained auth library.
- Server-side current-user and active-school resolution.
- Transaction-scoped tenant context.
- RLS policies on the first tenant-scoped tables.
- Audit record for security-sensitive provisioning/activation.
- Seed data for two synthetic schools and test users.

The first block must include executable tests proving:
- unauthenticated access is denied;
- a user without active membership is denied;
- a School A user cannot read/write School B records even with a guessed UUID;
- cross-tenant joins/exports do not leak rows;
- tenant context is cleared between pooled transactions;
- role escalation via request body/header is rejected;
- revoked/expired sessions fail;
- invitation tokens are single-use, expiring, and stored safely;
- audit records are written for activation and membership changes.

Do not build the complete panel UI in this first block. A small developer-only test page or API test harness is enough.

## Work sequencing

After the first block passes, work in these vertical slices:
1. Identity, tenant isolation, school provisioning, approved role assignments.
2. Admission and Account Manager handover + parent/guardian deduplication.
3. Student/staff master records and lifecycle.
4. Biometric device adapter contract + attendance event pipeline.
5. Academic structure, subject allocation, class teacher assignment.
6. Timetable and academic calendar.
7. Examination configuration and constraint-based timetable.
8. Room allocation and seating plan.
9. Finance ledger and fee-clearance service.
10. Hall tickets linked to the non-bypassable fee gate and published seating version.
11. Marks, moderation, result finalization, ZIP/PDF generation and object storage.
12. Promotion automation, RE workflow, TC issuance/archive.
13. HR attendance/leave/payroll preparation and Accountant disbursement.
14. Library, communication, notifications, reports, platform revenue share.
15. Finish all panel UI integration and cross-panel E2E flows.

This is an initial dependency order; adjust only when a documented dependency requires it.

## Stop conditions

Stop a block and fix it before continuing if:
- Any cross-tenant test fails.
- Any user can bypass a role or school membership boundary.
- Financial calculations are inconsistent.
- A payment or invitation can be processed twice.
- A hall ticket can be generated without cleared applicable fees.
- A student can be promoted twice or after TC issuance.
- Data can be deleted without the required audit/history protection.
- Migration rollback/forward behavior is unsafe.

## No fake completion

Never:
- replace a missing backend with hardcoded demo data and call it done;
- return success before a transaction commits;
- swallow an exception to make a UI appear successful;
- mock authorization in integration/E2E tests;
- use SQLite as a substitute for PostgreSQL RLS tests;
- mark a workflow complete while a required state or error path is missing.
