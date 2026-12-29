# Claude / Opus 5.6 Instructions

Read AGENTS.md first. It is the repository-wide contract and takes precedence over any conflicting convenience instruction.

Then read, in this order:
1. docs/product/approved-invariants.md
2. docs/product/functional-requirements.md
3. docs/architecture/architecture-baseline.md
4. docs/permissions/permission-model.md
5. docs/data/domain-data-map.md
6. docs/api/api-contract-standards.md
7. docs/security/security-and-verification.md
8. docs/engineering/implementation-protocol.md
9. The feature-specific workflow and permission documents before implementing that feature.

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
