# VidyaLedger School ERP

Specification-first, security-focused implementation of the VidyaLedger multi-tenant school ERP.

## Project status

- The Stitch export audit found 283 distinct HTML screens across 12 ERP panels and shared authentication.
- The export is a visual/prototype reference, not production React code or a working backend.
- The repository is prepared for iterative, test-gated implementation.
- The authoritative 283-row screen inventory (including exact panel assignments), exported-link map, and asset-deduplication report are committed under [docs/audit](./docs/audit/). The full Stitch archive and extracted 283-page source tree are **not yet present on GitHub**. Import them using [the archive-import guide](./docs/design/archive-import.md).
- Application runtime, backend, database migrations, executable application tests, and application CI are not implemented yet. Repository-preparation CI, Python CodeQL, full-history Gitleaks and OSV-Scanner workflows are present; OSV dependency scanning activates after the first lockfile is committed.
- Production readiness, security, and penetration testing have **not** been established.

## Start here

1. Read [AGENTS.md](./AGENTS.md) and [CLAUDE.md](./CLAUDE.md). Use the [Opus 5.6 start prompt](./docs/agent/OPUS-START-PROMPT.md) for the first coding session.
2. Read [approved product invariants](./docs/product/approved-invariants.md) and the [functional requirements for all 12 panels](./docs/product/functional-requirements.md).
3. Read [panel responsibilities](./docs/product/panel-responsibilities.md) and [workflow ownership](./docs/product/workflow-ownership.md).
4. Read the [architecture baseline](./docs/architecture/architecture-baseline.md), [domain data map](./docs/data/domain-data-map.md) and [API contract standards](./docs/api/api-contract-standards.md).
5. Read the [implementation protocol](./docs/engineering/implementation-protocol.md), [ADR decisions](./docs/decisions/) and [repository security settings](./docs/ops/repository-settings.md).
6. Read [security and verification gates](./docs/security/security-and-verification.md).
7. Read the [Opus readiness audit](./docs/audit/opus-readiness-audit.md).
8. Inspect the [historical screen inventory](./docs/audit/source-screen-inventory.csv) and the authoritative panel-labeled `source-screen-inventory.csv.gz` in [docs/audit](./docs/audit/).
9. Import the complete design archive using [docs/design/archive-import.md](./docs/design/archive-import.md).

## First implementation task

GitHub Issue [#1 — Implement Block 1: tenant-safe identity and school isolation](https://github.com/fogizxc/SCHOOLERP/issues/1).

## Core product constraints

- Exactly 12 ERP panels: Software Owner, School Owner, Principal, Vice Principal, Account Manager, Accountant, Teacher, Student, Parent, Librarian, Admission Officer, HR Manager.
- One school has exactly one campus. No branches.
- No transportation module.
- One school-wide attendance engine supports multiple compatible biometric devices and all school people.
- Applicable fee clearance is a non-bypassable condition for hall-ticket generation and download.
- Finalized passing results trigger automatic promotion; RE cases remain Principal-controlled.
- The Class Teacher's bulk result export is ZIP-only, containing one combined PDF with one student per page.
- Tenant isolation, financial integrity, auditability, and data protection are mandatory.

## Implementation philosophy

Build a **modular monolith**, not a microservice fleet. Implement one vertical slice at a time:

**specify → failing test → minimal implementation → pass tests → security checks → review → commit**

No feature is complete because a screen exists. It is complete only when its backend rules, authorization, persistence, tests, UI states, and audit requirements work together.

See [the implementation plan](./docs/engineering/implementation-plan.md) before starting application code.
