# First Implementation Block — Tenant-Safe Identity Foundation

This is the first coding assignment for Opus 5.6. It is intentionally a single vertical slice.

## Goal

Establish a runnable application skeleton and prove that authenticated school membership cannot cross tenant boundaries.

Do not build the full ERP in this block.

## Required implementation

1. Choose and pin the minimal toolchain from docs/architecture/architecture-baseline.md. Verify current stable compatibility first.
2. Create a minimal pnpm workspace with web and API apps only when needed for this slice.
3. Add strict TypeScript, formatting, lint, typecheck, unit/integration test commands, environment validation, and CI.
4. Add local PostgreSQL via Docker Compose.
5. Implement the first migration set for:
   - schools/tenants;
   - users/identity mapping (owned by the selected auth library);
   - school memberships;
   - approved role templates/assignments;
   - audit log for invitation activation and membership changes.
6. Implement Better Auth 1.7.32 and matching Drizzle adapter exactly as ADR-0002 specifies. Argon2id is mandatory: prove the library's documented custom-hash integration using a maintained Argon2 implementation, including parameters, verify/rehash, native runtime compatibility and migration tests. Implement the exact staff/platform idle and absolute session lifetimes plus __Host- cookies. If any requirement cannot be proven, stop and request an explicit replacement ADR; never silently fall back to scrypt. Never hand-roll password/session/MFA cryptography.
7. Implement secure invitation activation and server-side session integration for the first School Owner and Account Manager.
8. Resolve current user, active school, and permissions server-side.
9. Establish transaction-scoped tenant context and RLS on initial tenant-scoped tables.
10. Create two synthetic schools and representative users for testing.

## Required failing-first tests

Write these tests before or alongside the implementation and verify RED then GREEN:

- Protected endpoint returns unauthenticated response without a valid session.
- A user without an active membership cannot enter a school workspace.
- A School A user cannot read a School B row by guessing its UUID.
- A School A user cannot update or delete a School B row by guessing its UUID.
- A query/join/export cannot leak cross-school rows.
- A forged school ID header/body/query parameter cannot switch tenant context.
- Runtime database role cannot bypass RLS.
- A pooled connection used for School A cannot leak its context into the next School B request.
- Membership revocation immediately removes authorization.
- Expired/revoked sessions fail; staff and platform-admin idle and absolute limits are independently tested.
- Argon2id password hashes are produced and verified through the maintained library integration; legacy/rehash behavior is explicit and tested.
- Production cookie attributes meet the exact __Host- contract.
- Invitation activation is single-use and expires.
- Account Manager cannot assign arbitrary roles or privileges.
- Audit events are recorded for provisioning, invitation activation, and membership changes.

Use real PostgreSQL for RLS tests, not SQLite or mocked RLS.

## Acceptance criteria

The block is complete only when:
- A clean clone can install, configure, migrate, seed, test, and run.
- Unit, integration, lint, typecheck, and build checks pass.
- All cross-tenant and role-escalation tests pass.
- At least two independent school tenants are exercised.
- The code has no secrets or real student data.
- The whole diff is reviewed.
- ADRs, local run instructions, and test evidence are committed.
- Any skipped check is explicitly reported.

## Explicit exclusions

Do not build admissions, payments, examination screens, attendance device adapters, results, payroll, or production dashboards in this first block.

Do not mark the entire product secure or complete after this block. It establishes only the first tenant-safe foundation.
