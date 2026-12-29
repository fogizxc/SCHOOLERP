# Coding Agent Skills — Curated Registry

Use a small set of complementary skills. Do not install every skill found on GitHub. Skills are executable instructions from third parties; inspect their source, license, permissions, and behavior before installation.

Repository revisions checked on 2026-12-29:

| Skill source | Pinned revision | Intended use | License note |
|---|---|---|---|
| Ponytail — https://github.com/DietrichGebert/ponytail | c01848810e995f356b91dfcf5d1d24fa8c5dda67 | YAGNI, reuse existing code, review whole affected behavior, find bugs/security/perf/test gaps, identify code to remove | MIT |
| Superpowers — https://github.com/obra/superpowers | 522986dabe61efd8bee711a6ffe30df679cf6195 | Brainstorming where needed, implementation plans, TDD, systematic debugging, code review, verification before completion | Verify license at installation; preserve upstream notices |
| Trail of Bits Skills — https://github.com/trailofbits/skills | c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5 | Security audit context, entry-point analysis, differential review, code improvement; select only relevant plugins | Repository declares CC-BY-SA-4.0; comply with license, do not silently relicense/vendor |
| Anthropic Agent Skills — https://github.com/anthropics/skills | Inspect current commit at installation | Use frontend-design selectively when implementing/refining React UI; not required for backend modules | Follow upstream license/notice requirements |

## Skill usage policy

- Prefer installing official marketplace plugins where available.
- Pin a release or commit; record installed version and source URL in docs/agent/skill-lock.md.
- Review skill instructions before activation.
- Do not allow a skill to run destructive commands, access production secrets, or change deployment resources without explicit authorization.
- Skills do not replace tests, linters, static analyzers, CI, or human review.
- If skills conflict, repository requirements and product invariants take precedence.
- Use Ponytail to remove unnecessary abstractions and duplicated code, but never remove validation, authorization, auditability, error handling, accessibility, or required tests.
- Use Superpowers' TDD and verification flow for each vertical slice. Avoid excessive planning rituals for a small, clearly scoped change.
- Use Trail of Bits security skills only for relevant audit/review work. Supplement them with deterministic tools and explicit test cases.
- Use frontend-design only for real frontend implementation/refinement; preserve the approved VidyaLedger visual system instead of allowing a skill to restyle the whole product.

## Recommended activation by task

- New feature or unclear requirement: Superpowers brainstorming (short), then writing-plans.
- Each implementation block: Superpowers test-driven-development.
- Bug investigation: Superpowers systematic-debugging.
- Before completion: verification-before-completion and requesting-code-review.
- Whole change / simplification audit: Ponytail review; whole codebase audit at milestones: Ponytail audit.
- Security-sensitive modules: Trail of Bits audit-context-building, entry-point-analyzer, and differential-review where applicable.
- React visual implementation: Anthropic frontend-design, constrained by docs/design/design-handoff.md.

## Do not accumulate skills

If two skills give materially overlapping guidance, keep the one with clearer, more actionable value. Review the registry quarterly and remove stale/unmaintained or unused entries.
