# VidyaLedger — Repository Instructions for Coding Agents

These instructions apply to every agent and contributor. Read this file before changing code. For Opus 5.6, also read CLAUDE.md.

## Mission

Build VidyaLedger as a secure, maintainable, multi-tenant School ERP. The repository is currently in preparation: do not assume the Stitch HTML export is production application code. The first implementation milestone is a tested identity and tenant-isolation vertical slice.

## Non-negotiable product invariants

Read docs/product/approved-invariants.md and docs/product/functional-requirements.md. In summary:

- Exactly 12 panels; do not introduce extra panels.
- One school is one independent tenant and has exactly one campus. No branches.
- No transportation module.
- The same school-wide attendance engine serves students and all staff roles using any number of compatible biometric devices.
- Hall-ticket generation and download require confirmed fee clearance. There is no manual or role-based bypass.
- Approved fee waivers/concessions must first be reflected in the authoritative financial ledger.
- Passing students are automatically promoted after final results are approved and finalized; RE cases are handled by the Principal.
- Principal-issued TC immediately removes the student from active lists and future promotion while preserving history.
- Class Teacher bulk result export is ZIP-only; the ZIP contains one combined PDF with one student per page.
- One parent/guardian identity can be linked to multiple children; support multiple authorized guardians without duplicating the same person.
- The default platform revenue share is 1% of eligible transactions. Eligibility scope is not fully specified; do not invent it.

## Engineering operating loop

Work in small vertical slices. For each slice:

1. Read the relevant product invariant, workflow, permissions, and design reference.
2. Inspect existing code and reuse established patterns.
3. Write the smallest failing test that proves the expected behavior.
4. Run it and record the expected failure (RED).
5. Implement the minimum complete behavior (GREEN).
6. Refactor only when it improves clarity without changing behavior.
7. Run focused tests, full relevant tests, typecheck, lint, migration checks, and security checks.
8. Review the complete diff, including callers, authorization, audit events, and failure paths.
9. Commit the slice with a clear message.

Do not implement a large module before establishing its tests. Never report a test as passed unless you ran it and observed the result.

## First implementation slice

Start with identity, school membership, tenant context, and database isolation. This foundation must prove:

- Unauthenticated requests cannot access protected school data.
- A user can only access a school where they have an active membership.
- Tenant A cannot read, update, delete, or infer Tenant B records, even when IDs are known.
- Role escalation and forged tenant headers are rejected.
- Tenant context is transaction-scoped and cannot leak through pooled connections.
- Database row-level security provides defense in depth.
- Sessions can be revoked and expiry is enforced.
- Sensitive administrative changes are audited.

Do not start with dashboard screens or broad feature development before this slice passes.

## Architecture discipline

- Prefer a modular monolith and clear module boundaries.
- Do not introduce microservices, Kubernetes, Redis, event sourcing, CQRS, generic repositories, plugin systems, or custom frameworks without a measured requirement and an approved ADR.
- Use one authoritative implementation for each business rule.
- Keep domain logic out of React components and route handlers.
- Validate every trust boundary.
- Use explicit authorization checks on every protected operation; never rely on hidden UI controls.
- Use database constraints and transactions for integrity-sensitive rules.
- Use idempotency for payments, webhooks, bulk jobs, and retries.
- Do not use floating-point arithmetic for money.
- Never silently weaken a business invariant to make a demo pass.

## Security and data protection

Read docs/security/security-and-verification.md, docs/ops/repository-settings.md, docs/decisions/feature-readiness-gates.md and the accepted ADRs. ADR-0002 requires Argon2id, database-backed sessions, 30m idle/12h absolute staff sessions, 15m idle/8h absolute platform-admin sessions and production __Host- cookies. Never silently use Better Auth's scrypt default; prove the maintained Argon2id integration or stop for an owner-approved ADR change. Treat all school data as sensitive. Tenant isolation, least privilege, secure sessions, safe file access, auditability, encryption in transit, secret hygiene, and tested backup/restore are mandatory.

Security testing must run only against local or explicitly authorized staging environments with synthetic data. Never run destructive scans, load tests, or penetration tests against production or third-party systems without explicit authorization.

## UI implementation

Use the Stitch export as a visual and workflow reference, not as the application runtime. Treat imported HTML and inline scripts as untrusted input: inspect as text; do not execute, serve, or open it in a normal network-enabled browser. If visual preview is essential, use a disposable isolated browser/container with network access disabled. If the Tailwind CDN dependency prevents offline rendering, build a local CSS bundle from the pinned Tailwind package in a separate trusted build environment, verify it against the lockfile/package integrity, copy only the generated CSS into the disposable preview container, and patch a disposable copy of the HTML to reference that local stylesheet. Strip scripts from the preview copy, keep network access disabled, and never modify or execute the committed source as a workaround. Follow docs/design/design-handoff.md. Preserve the VidyaLedger visual language, but improve usability where needed. Do not reproduce placeholder actions as if they were real backend operations.

## Documentation

Update product, API, architecture, permission, test, and operational documentation when behavior changes. Record material architecture or business-rule changes as ADRs. Keep one source of truth; mark superseded documents clearly.

## Definition of done for a vertical slice

A slice is complete only when:
- Acceptance criteria are met.
- Unit and integration tests pass.
- Relevant tenant-isolation and authorization tests pass.
- Database constraints/migrations are verified.
- Error, retry, and idempotency paths are handled where applicable.
- No secrets or sensitive personal data are logged.
- UI uses real API contracts and all visible actions have meaningful behavior.
- Accessibility and responsive behavior are checked.
- The diff is reviewed and documentation is updated.

A green visual checker alone is not proof of functional or security correctness.


## Additional execution and review references

Before implementation, follow docs/agent/BUILD-EXECUTION-PLAYBOOK.md. Use docs/architecture/module-boundaries-and-integration-contracts.md, docs/security/threat-model-and-control-matrix.md, docs/testing/product-acceptance-and-adversarial-test-matrix.md, and docs/design/screen-integration-runbook.md as implementation checklists. These documents supplement and never override approved invariants, accepted ADRs or the open-decision register. Before implementing a feature, apply docs/decisions/feature-readiness-gates.md and block only the affected feature where product decisions remain open.
