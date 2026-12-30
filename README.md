# VidyaLedger School ERP

Specification-first, security-focused implementation of the VidyaLedger multi-tenant School ERP.

## Current repository status

- The repository contains **283 HTML-only Stitch reference pages**, merged into `main` through PR [#9](https://github.com/fogizxc/SCHOOLERP/pull/9).
- The pages are stored under `design-reference/stitch-pages/stitch_premium_school_erp_system/**/code.html`.
- The Stitch pages are standalone visual prototypes, not production React components, APIs, or a working ERP.
- The source screenshots and image assets are **not** included in this HTML-only import. Some prototypes refer to local image paths that therefore will not resolve in this repository.
- The export contains approximately 4,810 relative navigation references that do not resolve against the exported `<screen-folder>/code.html` layout. Do not rely on prototype links for production routing.
- The canonical panel-labelled source inventory is in `docs/audit/source-screen-inventory.csv.gz`; the panel totals are in `design-reference/panel-screen-counts.csv`. Generate the 283-row source manifest with `python scripts/generate_screen_manifest.py`. It intentionally leaves production routes unassigned until the corresponding API and permission contracts exist.
- This repository is still a **specification and design handoff**. There is no application runtime, package manifest/lockfile, database migration set, backend, production React frontend, or executable application test suite yet.
- Repository-preparation CI, Python CodeQL, full-history Gitleaks, OSV workflow and Dependabot configuration are present. The current OSV workflow intentionally skips its scanner step until a dependency manifest/lockfile is committed. CodeQL currently scans the Python preparation tooling only.
- Production readiness, application security, tenant isolation, and penetration testing have **not** been established.

The missing original ZIP, screenshot assets, and route manifest do **not** block the first backend foundation task. Do not re-run the old full-archive publisher just to begin Issue #1.

## Start here

1. Read [AGENTS.md](./AGENTS.md) and [CLAUDE.md](./CLAUDE.md). Use the [Opus 5.6 start prompt](./docs/agent/OPUS-START-PROMPT.md).
2. Read [approved product invariants](./docs/product/approved-invariants.md) and [functional requirements for all 12 panels](./docs/product/functional-requirements.md).
3. Read [panel responsibilities](./docs/product/panel-responsibilities.md), [workflow ownership](./docs/product/workflow-ownership.md), and the [permission model](./docs/permissions/permission-model.md).
4. Read the [architecture baseline](./docs/architecture/architecture-baseline.md), [domain data map](./docs/data/domain-data-map.md), and [API contract standards](./docs/api/api-contract-standards.md).
5. Read the [feature readiness gates](./docs/decisions/feature-readiness-gates.md), [implementation protocol](./docs/engineering/implementation-protocol.md), [first implementation block](./docs/engineering/first-implementation-block.md), relevant ADRs, and [security verification requirements](./docs/security/security-and-verification.md).
6. Review the [current Opus readiness audit](./docs/audit/opus-readiness-audit.md) and [Stitch design handoff](./docs/design/design-handoff.md).
7. Use the 283-page reference directory only when a workflow or UI decision needs visual context. The HTML is untrusted reference material and is not the application runtime.

## First implementation task

GitHub Issue [#1 — Implement Block 1: tenant-safe identity and school isolation](https://github.com/fogizxc/SCHOOLERP/issues/1).

Start this work on a focused branch from the latest `main`. Do not begin dashboard/page implementation before the identity and tenant-isolation tests pass.

## Core product constraints

- Exactly 12 ERP panels: Software Owner, School Owner, Principal, Vice Principal, Account Manager, Accountant, Teacher, Student, Parent, Librarian, Admission Officer, HR Manager.
- One school has exactly one campus. No branches.
- No transportation module.
- One school-wide attendance engine supports multiple compatible biometric devices.
- Applicable fee clearance is a non-bypassable condition for hall-ticket generation and download.
- Approved waivers must be reflected in the authoritative ledger before they affect fee eligibility.
- Finalized passing results trigger automatic promotion; RE cases remain Principal-controlled.
- Principal-issued TC removes the student from active lists and future promotion while preserving historical records.
- Class Teacher result export is ZIP-only and contains one combined PDF with one student per page.
- Tenant isolation, financial integrity, auditability, and data protection are mandatory.

## Implementation philosophy

Build a **modular monolith**, not a microservice fleet. Implement one vertical slice at a time:

**specify → failing test → minimal implementation → pass tests → security checks → review → commit**

No feature is complete because a screen exists. It is complete only when its backend rules, authorization, persistence, tests, UI states, and audit requirements work together.

See the [implementation roadmap](./docs/engineering/implementation-plan.md) before expanding beyond the first foundation block.


## Opus implementation references

- [Build execution playbook](./docs/agent/BUILD-EXECUTION-PLAYBOOK.md)
- [Module boundaries and integration contracts](./docs/architecture/module-boundaries-and-integration-contracts.md)
- [Threat model and security control matrix](./docs/security/threat-model-and-control-matrix.md)
- [Product acceptance and adversarial test matrix](./docs/testing/product-acceptance-and-adversarial-test-matrix.md)
- [Screen integration runbook](./docs/design/screen-integration-runbook.md)

These are implementation aids, not evidence that the application is built or secure. Opus must execute tests and report actual outcomes.
