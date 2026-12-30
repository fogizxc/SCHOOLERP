# Opus Build Execution Playbook

Purpose: remove avoidable discovery and architecture churn so Opus can implement VidyaLedger in small, complete, verifiable increments.

## Authority

Read AGENTS.md first. Product truth is in docs/product/approved-invariants.md and docs/product/functional-requirements.md; unresolved decisions are in docs/decisions/open-decisions.md. Accepted ADRs govern technical choices. This playbook is an execution guide, not permission to override those sources.

If documents conflict: approved product invariants beat older narratives and screen prototypes; an open decision is not an implementation choice; security requirements cannot be weakened to satisfy a visual prototype; record conflicts and stop only the affected feature.

## Operating rules

- Start with code and tests after a short repository inspection. Do not create another architecture proposal unless a concrete code-level conflict requires an ADR.
- Implement one vertical slice at a time. A slice includes schema/migration, domain logic, authorization, API, UI integration where applicable, tests, audit behavior and docs.
- Follow RED → GREEN → REFACTOR → VERIFY. Capture actual commands and results; never claim a test passed if it was not run.
- Prefer the smallest maintainable solution. No microservices, Redis, Kubernetes, CQRS, event sourcing, generic repository layers, custom framework or speculative abstraction without measured need and an approved ADR.
- Use strict types, explicit domain names, small modules, explicit error handling and database constraints.
- The server is authoritative. Frontend checks improve usability but cannot grant access or eligibility.
- No fake APIs, mock success, placeholder handlers, silent fallbacks, TODO-only buttons or seed-only production logic.
- Use synthetic data only. No real student, guardian, staff, payment, biometric or school data in tests, logs, fixtures, screenshots or CI artifacts.
- Before adding a package, prove the platform or an existing dependency cannot safely do the job.

## Authentication hard gate

ADR-0002 is authoritative. Argon2id is mandatory through a documented Better Auth custom-hash interface and maintained Argon2 implementation. Do not accept Better Auth's default scrypt as an implicit substitute. Staff sessions are 30m idle/12h absolute; platform-administrator sessions are 15m idle/8h absolute. Production cookies use the exact __Host- contract in ADR-0002. Prove hashing, verification, rehash/migration, cookie flags, CSRF/origin behavior, MFA, idle timeout, absolute timeout and revocation in automated integration tests. If the pinned library cannot meet these requirements, stop and obtain an explicit ADR decision; do not silently weaken security.

## Dependency-aware implementation order

| Stage | Capability | Exit gate |
|---|---|---|
| 0 | Workspace, toolchain, CI, environment validation, local PostgreSQL | Clean clone installs reproducibly from committed lockfile; checks run in CI |
| 1 | Authentication, Argon2id password hashing, staff/platform sessions, initial School Owner and Account Manager invitation activation, school membership, tenant context, RLS, audit | Auth/session/invitation tests and real PostgreSQL cross-tenant negative tests pass under the restricted runtime role |
| 2 | Panel/role authorization, school setup, additional staff/student/guardian/Principal/Vice Principal provisioning and invitations | Every route/action has server-side policy tests; all later invitations are expiring, single-use, recipient-bound and revocable |
| 3 | Academic master data, sessions, classes, sections, subjects and rooms | Tenant constraints, history and ownership rules tested |
| 4 | Admission, guardian identity/linking, student and staff lifecycle | No duplicate guardian identity; admission numbers never reused; TC preserves history |
| 5 | Attendance engine and device adapter boundary | Duplicate/offline/replay/correction tests pass; device claims limited to verified adapters |
| 6 | Fees, ledger, payments, waivers and reconciliation | Exact arithmetic, idempotency, immutable ledger and reconciliation tests pass |
| 7 | Exams, timetable, rooms, seating and hall tickets | Capacity/conflict/stability tests; fee gate proven non-bypassable |
| 8 | Marks, moderation, final results, promotion and result package | Finalization/idempotency/history and ZIP/PDF shape tests pass |
| 9 | Library, HR, leave, payroll preparation and finance handoff | Confidentiality, role boundaries and accounting handoff tested |
| 10 | Reporting, notifications, audit views; platform commission as a separately gated feature | Tenant-safe reports and audit views; provider-confirmed messaging when provider is approved; commission calculation/payout remains disabled until PD-001 is approved |
| 11 | Full screen integration, accessibility and operational hardening | Every shipped route maps to an inventory item and has real API behavior |
| 12 | Staging security, backup restore, load and independent penetration testing | Evidence pack reviewed; no unresolved critical/high findings |

This is not permission to invent open business rules. Affected features remain blocked until their decisions are approved. Independent work in the same stage continues.

## Definition of a complete vertical slice

1. Acceptance criteria map to explicit tests.
2. Migration is reversible or has a documented safe forward-only recovery plan.
3. Domain invariant is enforced server-side and, where possible, by database constraints.
4. Authentication and authorization cover every read/write path, including exports, background jobs and nested resources.
5. Tenant context derives from a verified session and active membership, never client-supplied school IDs.
6. Concurrency, retries, idempotency and partial failures are addressed.
7. Sensitive state transitions are audited without secrets or unnecessary personal data.
8. UI has loading, empty, error, forbidden, validation and success states; visible controls have real behavior.
9. Unit, integration, authorization, tenant-isolation and relevant E2E tests pass.
10. Lint, typecheck, build, migration checks and dependency/security scans pass.
11. API contracts, permissions and operational documentation match code.
12. Diff is reviewed for complexity, data exposure, logging and side effects.

## Report after each block

Report scope; files/modules; migrations; routes/contracts; authorization policy; tests and exact commands; security tests; CI status; known limitations; open decisions; rollback/recovery notes; next smallest block. Separate verified facts from assumptions. Do not report a completion percentage without a defined denominator.

## Stop conditions

Do not invent money/fee/refund/tax/commission rules, role-grant authority, identity matching, guardian merge, biometric storage/consent, retention/erasure/legal hold, pass/grace/RE/promotion policy, or irreversible lifecycle behavior. Stop only the affected feature and continue unrelated safe work.
