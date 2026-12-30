# Opus 5.6 — Start Here

Use this as the first implementation prompt after opening the repository in Claude Code with Opus 5.6.

---

You are the lead engineer implementing VidyaLedger, a multi-tenant School ERP. The repository is https://github.com/fogizxc/SCHOOLERP.

## Mission and delivery rule

Do not generate all 12 portals or all features in one enormous change. Implement one tested vertical slice at a time. The first slice is GitHub Issue #1: identity, school membership, and PostgreSQL tenant isolation.

This is a code-first assignment. Do not spend the first session producing another architecture proposal or a documentation-only milestone. Inspect the repository, confirm the baseline, then implement the smallest complete foundation block with executable tests. Use RED → GREEN → REFACTOR → VERIFY. Stop before feature expansion if tenant-isolation tests fail.

## Verified repository state (2026-12-29)

- The current `main` branch contains 283 HTML-only Stitch references at `design-reference/stitch-pages/stitch_premium_school_erp_system/**/code.html` (merged by PR #9).
- The complete original ZIP, screenshots, and shared image assets are not in the repository. The imported HTML package is the requested design reference, not the application source.
- The prototypes contain about 4,810 relative links whose conventional target names do not map to the folder-specific `code.html` files. Do not use them as production routes.
- There is no production web/API code, package manifest, lockfile, database migration, or executable application test suite yet.
- Repository-preparation, Python CodeQL, Gitleaks and OSV workflow jobs have passed on the PR handoff branch. OSV's scanner step was skipped because there is no lockfile. CodeQL currently covers Python preparation scripts only. These checks do not test an application runtime.
- Issue #1 is the first implementation task and is open. Issue #3 was closed when the HTML-only import scope was completed. The original ZIP/screenshots are not currently tracked as work and do not block Issue #1.

Do not re-import the 283 HTML files. Do not run the old full-archive publisher as a prerequisite for the first backend block.

## Mandatory reading

Read before coding:
1. `AGENTS.md`
2. `CLAUDE.md`
3. `docs/product/approved-invariants.md`
4. `docs/product/functional-requirements.md`
5. `docs/product/panel-responsibilities.md` and `docs/product/workflow-ownership.md`
6. `docs/architecture/architecture-baseline.md` and `docs/architecture/technology-baseline-sources.md`
7. `docs/decisions/ADR-0001-modular-monolith.md` through `ADR-0006`
8. `docs/decisions/open-decisions.md` and `docs/decisions/feature-readiness-gates.md`
9. `docs/permissions/permission-model.md`
10. `docs/data/domain-data-map.md` and `docs/data/tenancy-and-data-protection.md`
11. `docs/api/api-contract-standards.md`
12. `docs/security/security-and-verification.md`
13. `docs/testing/quality-gates.md`
14. `docs/engineering/implementation-protocol.md` and `docs/engineering/first-implementation-block.md`

Read `docs/design/design-handoff.md` and `docs/design/screen-integration-runbook.md` before frontend work. Generate the canonical 283-row source manifest with `python scripts/generate_screen_manifest.py` before mapping production routes; never invent routes from prototype links. Use the 283 HTML pages as visual reference only; no source screenshots are committed and prototype links are not valid production routes.

## Non-negotiable product constraints

- Exactly 12 panels; no extra panels.
- One independent school = exactly one campus; no branches.
- No transportation module.
- One school-wide Attendance Engine supports compatible biometric devices and all school people independent of role.
- Hall-ticket generation and download require authoritative confirmed fee clearance; no role, API, batch, cache, or UI override.
- Approved fee waivers/concessions affect eligibility only after the ledger transaction commits.
- Passing students are automatically promoted after final result finalization; RE cases are Principal-controlled.
- Principal-issued TC removes the student from active rosters and future promotion while preserving history.
- Bulk result export is ZIP-only and contains one combined PDF, one student per page.
- Parent/guardian identity is per real person and reusable across children; support multiple distinct authorized guardians.
- The platform revenue-share rate is 1%, but eligible transaction scope is unresolved. Do not implement commission calculations until the scope is approved.
- Never invent decisions about money, tax, identity, privacy, role authority, or irreversible student lifecycle rules.

## Execution playbook and module contracts

Use docs/agent/BUILD-EXECUTION-PLAYBOOK.md for implementation sequence and definition of done. Use docs/architecture/module-boundaries-and-integration-contracts.md for module ownership, docs/security/threat-model-and-control-matrix.md for threat controls, docs/testing/product-acceptance-and-adversarial-test-matrix.md for negative tests, and docs/design/screen-integration-runbook.md when integrating the 283 visual references. These guides do not override approved invariants, accepted ADRs or the open-decision register.

Do not spend a session writing another specification. After confirming the baseline, implement the next complete vertical slice and prove it with tests. If a business decision is open, block only that affected feature.

## First engineering block — Issue #1

Authentication hard gate: ADR-0002 requires Argon2id through Better Auth's documented custom password hash/verify callbacks and a maintained Argon2 implementation. The Better Auth documentation demonstrates this integration; see https://better-auth.com/docs/authentication/email-password. The default scrypt implementation is not an approved substitute. Use the documented Argon2id mode and parameters as a starting point (64 MiB memory, 3 iterations, 4 lanes, 32-byte output), then validate security guidance, latency and memory pressure under realistic concurrent login load. The initial production system must not silently migrate existing scrypt credentials; if any exist, implement and test an explicit compatibility/rehash plan. Staff session limits are 30m idle/12h absolute; platform-admin limits are 15m idle/8h absolute. Production cookies must meet the __Host- contract in ADR-0002.

Establish a minimal, production-minded modular-monolith foundation. Starting stable-version pins checked on 2026-12-29 (revalidate stable status, peer compatibility and security advisories before creating the lockfile):
- Node.js 26.13.0 LTS; pnpm 12.31.0; TypeScript 7.1.2.
- React/React DOM 19.3; Vite 8.4.6; Tailwind CSS 4.3.5.
- Fastify 5.12.10 or a later patched compatible 5.x release; do not use 5.12.9 or earlier.
- Better Auth 1.7.32 and matching `@better-auth/drizzle-adapter` 1.7.32.
- PostgreSQL 18.7; Drizzle ORM 0.45.4.
- Vitest 5.1.2; Playwright 1.66.1 when browser E2E is introduced.

These are starting pins, not a generated lockfile or a guarantee of peer compatibility. If a later stable patch is safer, update the ADR/docs/issue together and prove compatibility; do not silently downgrade or adopt prereleases.
- Validate the currently supported stable toolchain and security advisories before installation. The versions in `docs/architecture/architecture-baseline.md` are a proposed starting baseline, not permission to ignore peer compatibility or newer advisories.
- Create only the minimum pnpm workspace/apps/packages required for this slice.
- Pin exact direct/transitive dependency resolution with a committed lockfile.
- Add strict TypeScript, lint, typecheck, build, environment validation, unit/integration tests, and CI.
- Add local PostgreSQL through Docker Compose and a reproducible migration/seed workflow.
- Separate migration/owner credentials from the runtime API role. Runtime role must be non-superuser, not own tenant tables, and have no BYPASSRLS.
- Model schools, global identities, active memberships, approved role templates/assignments, and required audit records.
- Use the maintained auth library selected by ADR-0002; do not hand-roll password/session/MFA cryptography.
- Resolve identity, active membership, role, and school context server-side.
- Set transaction-local `app.user_id` and `app.school_id` only after validating session and active membership.
- RLS is default-deny without context; apply FORCE ROW LEVEL SECURITY where appropriate.
- Keep global auth identity/session tables separate from school-owned student/person records.
- Seed two synthetic independent schools for integration tests.

## Required failing-first proof tests

Use real PostgreSQL and the restricted runtime role. Verify RED for each test before implementing the behavior, then GREEN:
- Unauthenticated request is denied.
- User without active membership is denied.
- School A cannot read, insert, update, or delete School B records, even with known UUIDs.
- Forged school IDs in headers, body, query, or path cannot change tenant context.
- Membership bootstrap exposes only the authenticated user's own memberships.
- Revoked membership cannot establish a school context.
- Runtime role cannot bypass RLS or access tenant tables as their owner.
- Transaction-local tenant context does not leak through pooled connections.
- Parallel requests for different schools cannot contaminate one another.
- Joins, counts, searches, exports, and background operations remain tenant-scoped.
- Invitation activation is single-use, expires, and is safely stored.
- Account Manager cannot grant arbitrary roles or elevate itself.
- Session revocation/expiry works; sensitive provisioning and membership changes are audited.

Never use SQLite or mocked RLS as evidence of PostgreSQL isolation.

## Workflow

1. Read docs/audit/opus-readiness-audit.md. Confirm PR #10 is merged into main, verify the live main branch protection/ruleset is active (not merely present as JSON), then switch to the latest main, inspect git status, and establish the clean-clone baseline. If either repository gate is unmet, do not begin the long implementation series; report the exact blocker.
2. Create a focused branch for Issue #1. Do not commit directly to `main`.
3. Verify exact package versions, Node/pnpm compatibility, Better Auth/Fastify/Drizzle integration, and current advisories.
4. Bootstrap only the foundation required for this issue.
5. Add failing PostgreSQL and API tests before implementing each control.
6. Implement the smallest complete vertical slice.
7. Run focused tests, full relevant tests, typecheck, lint, build, migration checks, CodeQL, Gitleaks, and OSV; state clearly when a check is unavailable or skipped.
8. Review the full diff and simplify with Ponytail without deleting security controls or tests.
9. Use Superpowers TDD/systematic-debugging/verification practices and relevant Trail of Bits skills where actually installed. The skill registry is guidance, not proof that skills are installed.
10. Update docs/ADRs with real decisions and evidence, then open a PR. Do not merge automatically.

Do not start admissions, finance, attendance hardware, exams, results, payroll, or all portal UI before the tenant-isolation block passes. Do not claim the system is secure, attack-proof, production-ready, or fully tested from this foundation alone.

If a decision affects money, privacy, identity, permissions, legal/tax treatment, or irreversible student lifecycle behavior and remains open, stop that affected feature and record the exact product decision needed. Continue unrelated foundation work only where safe.
