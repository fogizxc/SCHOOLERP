# Opus 5.6 — Start Here

Use this as the first task prompt after opening the repository in Claude Code with Opus 5.6.

---

You are the lead engineer implementing VidyaLedger, a multi-tenant School ERP. Your source repository is https://github.com/fogizxc/SCHOOLERP.

Do not generate all 12 portals and all features in one enormous change. Work one tested vertical slice at a time. The first slice is Issue #1: identity, school membership and PostgreSQL tenant isolation.

## Mandatory reading

Read these files before changing code:
1. \`AGENTS.md\`
2. \`CLAUDE.md\`
3. \`docs/product/approved-invariants.md\`
4. \`docs/product/functional-requirements.md\`
5. \`docs/architecture/architecture-baseline.md\`
6. \`docs/architecture/technology-baseline-sources.md\`
7. \`docs/decisions/ADR-0001-modular-monolith.md\` through \`ADR-0006\`
8. \`docs/permissions/permission-model.md\`
9. \`docs/data/domain-data-map.md\`
10. \`docs/api/api-contract-standards.md\`
11. \`docs/security/security-and-verification.md\`
12. \`docs/engineering/implementation-protocol.md\`
13. \`docs/engineering/first-implementation-block.md\`
14. \`docs/decisions/open-decisions.md\`

Also read the Stitch handoff before beginning any UI work. The full archive is tracked separately in Issue #3 and is not yet available in GitHub.

## Non-negotiable product constraints

- Exactly 12 panels, no extra panels.
- One school is one independent tenant with exactly one campus; no branches.
- No transportation module.
- One school-wide Attendance Engine supports any number of compatible biometric devices and all school people independent of role.
- Hall-ticket generation and download require authoritative confirmed fee clearance; no overrides.
- Passing students are automatically promoted after final result finalization; RE is Principal-controlled.
- Principal issues TC; a TC student is removed from active rosters/future promotion with historical records preserved.
- Bulk result export is ZIP-only and contains one combined PDF, one student per page.
- Parent identities can link to multiple children; multiple distinct guardians are supported.
- Default platform revenue share is 1%; do not implement commission until eligible transaction scope is approved.

## First engineering block

Create a minimal, production-minded modular monolith foundation:
- Node.js 26.13.0 LTS, pnpm 12.0.0 and TypeScript 7.1.2 (confirm peer compatibility).
- Fastify 5.12.9.
- Better Auth 1.7.30 with matching Drizzle adapter.
- PostgreSQL 18.7 and Drizzle ORM 0.45.4 stable.
- Strict TypeScript, lint, typecheck, migrations, tests, environment validation and CI.
- Keep all exact dependency versions and the pnpm lockfile committed.
- Separate migration and runtime PostgreSQL roles; runtime role must be non-superuser and must not have BYPASSRLS.
- Use transaction-local \`app.user_id\` and \`app.school_id\` only after validating session and active membership.
- RLS is default-deny without context; use FORCE ROW LEVEL SECURITY where appropriate.
- Keep global auth tables separate from school-owned student/person records.
- Do not hand-roll password/session/MFA cryptography.

## Required failing-first proof tests

Use real PostgreSQL and the restricted runtime role. Write tests, observe the intended RED failure, implement the minimum solution, and then observe GREEN:
- Unauthenticated request denied.
- User without active school membership denied.
- School A cannot read, insert, update or delete School B records, including with a guessed UUID.
- Forged school ID header/body/query cannot change the tenant context.
- Membership bootstrap exposes only the authenticated user's own memberships.
- Revoked membership cannot establish tenant context.
- RLS is enforced by a non-owner, non-BYPASSRLS database role.
- Pooled DB connections do not retain tenant settings between transactions.
- Parallel requests for School A and School B do not contaminate one another.
- Joins, counts, search and exports remain tenant-scoped.
- Invitation activation is single-use, expiring, and safely stored.
- Account Manager cannot grant arbitrary roles or elevate itself.
- Session revocation/expiry and sensitive-event audit work.

Never use SQLite or mocked RLS as proof of PostgreSQL isolation.

## Workflow

1. Inspect repository, branch, clean state and current CI results.
2. Create a focused implementation branch from main.
3. Bootstrap minimum workspace and lockfile.
4. Add migrations and auth integration.
5. Add the failing PostgreSQL/tenant tests before the implementation of each control.
6. Implement the smallest complete vertical slice.
7. Run focused tests, all relevant tests, typecheck, lint, migrations, CodeQL, Gitleaks and OSV.
8. Review the full diff and simplify with Ponytail.
9. Document decisions and test evidence.
10. Open a PR; do not merge automatically.

Use Superpowers TDD/systematic-debugging/verification and the relevant Trail of Bits security skills where installed. Skills never override this repository specification.

Do not begin admissions, finance, attendance devices, exams, results, HR, or all portal UI until the first tenant-isolation block passes. Do not claim production-ready, secure, tested, or attack-proof without evidence.

If a decision affects money, privacy, identity, permissions, law/tax treatment or irreversible student lifecycle behavior and remains open, stop that affected feature and document the exact decision needed. Do not guess.
