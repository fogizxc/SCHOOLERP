# Claude / Opus 5.6 Instructions

Read AGENTS.md first. It is the repository-wide contract and takes precedence over any conflicting convenience instruction.

Then read, in this order:
1. docs/product/approved-invariants.md
2. docs/product/functional-requirements.md
3. docs/architecture/architecture-baseline.md
4. docs/architecture/technology-baseline-sources.md
5. docs/decisions/ADR-0002-authentication-provider.md
6. docs/decisions/open-decisions.md and docs/decisions/feature-readiness-gates.md
7. docs/decisions/ADR-0003-postgres-tenant-isolation.md
8. docs/decisions/ADR-0004-financial-data-integrity.md
9. docs/decisions/ADR-0005-background-work-and-file-storage.md
10. docs/decisions/ADR-0006-frontend-screen-integration.md
11. docs/permissions/permission-model.md
12. docs/data/domain-data-map.md
13. docs/api/api-contract-standards.md
14. docs/security/security-and-verification.md
15. docs/engineering/implementation-protocol.md
16. The feature-specific workflow and permission documents before implementing that feature.

## Required reading additions

Before implementation, read docs/decisions/feature-readiness-gates.md and docs/agent/BUILD-EXECUTION-PLAYBOOK.md, docs/architecture/module-boundaries-and-integration-contracts.md, docs/security/threat-model-and-control-matrix.md, docs/testing/product-acceptance-and-adversarial-test-matrix.md, and docs/design/screen-integration-runbook.md. Read feature-specific sections relevant to the current slice; do not reread the entire repository for every task.

## Avoid documentation churn

Do not create another architecture/specification document as a substitute for implementation. Update existing source-of-truth docs only when code or an approved decision changes. If a business decision is open, block only that affected feature and continue independent work.

## Authentication hard gate

Argon2id is mandatory through a documented Better Auth custom-hash interface and a maintained implementation. Staff sessions are 30m idle/12h absolute; platform-admin sessions are 15m idle/8h absolute; production cookies use the __Host- contract. Never silently accept scrypt defaults. Prove these behaviors in integration tests or stop for an explicit ADR decision.

## Required behavior

- Start by inspecting the repository and verifying the current branch and test baseline.
- Do not build all modules in one giant change.
- Begin with the identity + school membership + tenant isolation vertical slice.
- Use test-driven development: RED → GREEN → REFACTOR.
- After each implementation block, run the focused tests and relevant security checks before moving to the next block.
- Use Ponytail to challenge unnecessary code and review the whole affected behavior.
- Use Superpowers' TDD, systematic debugging, and verification practices where available.
- Use Trail of Bits security skills for focused security reviews where available.
- Do not install every available skill. Use the curated list in docs/agent/skills-registry.md.
- Never treat a UI click simulation as a production implementation.
- Never bypass a product invariant to make a screen or test pass.
- Do not claim complete, secure, tested, or production-ready without evidence.

## Code-first, test-every-block rule

The first code block must establish a working, tested foundation, not another documentation-only milestone. Implement the smallest complete identity/tenant vertical slice and its tests. Stop feature expansion if its cross-tenant isolation tests fail. Once it passes, proceed module by module using the implementation plan.

## Decision discipline

If a requirement is ambiguous but non-critical, document a conservative assumption and keep it configurable. If it affects money, identity, privacy, authorization, legal/tax treatment, or irreversible student lifecycle actions, do not invent a rule; mark it blocked and request a product decision. Use ADRs for technical decisions that materially affect future work.
