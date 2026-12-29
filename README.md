# VidyaLedger School ERP

Specification-first, security-focused implementation of the VidyaLedger multi-tenant school ERP.

## Project status

- The Stitch design handoff contains 283 canonical screen exports across 12 panels and shared authentication.
- The export is a visual/prototype reference, not production React code or a working backend.
- The repository is prepared for an iterative, test-gated implementation.
- Production readiness, security, and penetration testing have **not** been established.

## Start here

1. Read [AGENTS.md](./AGENTS.md) and [CLAUDE.md](./CLAUDE.md).
2. Read [approved product invariants](./docs/product/approved-invariants.md).
3. Read [panel responsibilities](./docs/product/panel-responsibilities.md) and [workflow ownership](./docs/product/workflow-ownership.md).
4. Read [architecture baseline](./docs/architecture/architecture-baseline.md).
5. Read [implementation protocol](./docs/engineering/implementation-protocol.md).
6. Read [security and verification gates](./docs/security/security-and-verification.md).
7. Use [panel screen counts](./design-reference/panel-screen-counts.csv) and [design handoff instructions](./docs/design/design-handoff.md). Import the full per-screen manifest from the Stitch audit bundle before frontend route integration.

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
