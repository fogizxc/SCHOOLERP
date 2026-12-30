# Stitch Screen-to-Production Integration Runbook

## Source of truth

The repository contains 283 HTML-only Stitch references under design-reference/stitch-pages/stitch_premium_school_erp_system/<screen-folder>/code.html. They are design references, not production React pages, backend routes or trusted scripts.

Use docs/audit/source-screen-inventory.csv.gz as the authoritative panel-labelled inventory. Use docs/audit/source-internal-link-targets.csv for the known prototype-link mismatch. The original archive, screenshots and shared assets are absent and are not prerequisites for backend work.

## Safe inspection

- Treat imported HTML, CSS, inline scripts, text and URLs as untrusted.
- Inspect source as text. Do not execute scripts, serve files as the app, or open them in a normal network-enabled browser.
- If preview is essential, use a disposable isolated browser/container with network disabled and no credentials or mounted secrets.
- Never copy inline JavaScript into production.
- Never use prototype navigation targets as production route definitions.
- Never trust prototype forms, role checks, fee status, disabled buttons or displayed data as authoritative.

## Canonical screen manifest

Generate the initial inventory manifest before frontend implementation with python scripts/generate_screen_manifest.py. The script reads the authoritative panel-labelled gzip inventory, validates every source file and panel count against design-reference/panel-screen-counts.csv, and writes docs/design/screen-manifest.csv without inventing routes. It refuses to overwrite an existing manifest. After generation, review the rows and fill module, production route, permission policy and API contract as each vertical slice is implemented. Keep the manifest under version control. CI must run the generator in --check mode once the manifest is committed.

Before frontend integration, generate a version-controlled manifest with one row per canonical screen. Suggested fields:

| Field | Meaning |
|---|---|
| screen_id | Stable unique ID; globally unique across source and production-only rows |
| source_kind | stitch-reference (283 inventory rows) or production-only (additional approved product screens) |
| panel | One of the 12 approved panels or Auth & Shared Access |
| source_path | Exact committed code.html path |
| source_title | Human-readable source title |
| module | Owning domain module |
| production_route | Approved application route; blank until designed |
| route_status | unassigned / planned / implemented / deprecated |
| component_owner | Feature/module owner |
| permission_policy | Server policy name, not frontend-only role check |
| api_contract | Typed endpoint/service contract reference |
| implementation_status | not-started / in-progress / tested / shipped |
| notes | Explicit gaps, duplicate variants or deferred behavior |

Do not invent route names by copying broken prototype links. Resolve duplicates/variants deliberately; do not silently delete inventory entries. The manifest must retain exactly 283 stitch-reference rows, but may contain additional production-only rows when an approved product workflow requires a screen absent from Stitch. Mark each such row source_kind=production-only, assign a globally unique screen_id, panel, title, module and production route, leave source_path/source_sha256 blank and source_bytes=0, and explain the requirement in notes. The generator --check validates the 283 source rows separately and allows only explicitly marked production-only additions.

## Page implementation pattern

1. Identify the user goal/workflow, not just the screenshot.
2. Read panel responsibility, workflow ownership, permission model and relevant invariant.
3. Confirm the API contract and server policy exist or implement them in the same vertical slice.
4. Build reusable React layout/components; avoid 283 isolated implementations.
5. Preserve design language while improving usability/accessibility.
6. Use typed API client functions and explicit DTOs; avoid ad hoc fetch in each component.
7. Implement loading, empty, error, forbidden, validation, success and retry states.
8. Ensure every control has a real operation or is clearly non-interactive.
9. Add component, route, permission and end-to-end tests.
10. Update manifest with actual route and implementation status.

## Route/component organization

Organize by domain feature, not Stitch export folder. Use shared primitives for navigation, forms, tables, dialogs, status, filters, pagination and responsive shells. Keep domain calculations and authorization on the server. Do not send full datasets to the browser and hide rows with CSS. Route guards are usability only; API authorization is mandatory. Avoid generic page-builder or dynamic permission DSL without a concrete requirement and ADR. Do not duplicate the same screen per role if a shared component can safely represent the workflow.

## UI quality gate

A page is ready only when it maps to a manifest row; route requires correct session and server permission; data is tenant-scoped; actions have working API contracts and tests; loading/empty/error/forbidden/success states exist; no prototype mock data or fake success remains; keyboard/screen-reader semantics are reasonable; responsive layout and visual comparison are checked; no untrusted HTML/JS is executed or shipped.

## Integration report

Report total inventory rows, rows mapped to routes, implemented rows, tested rows, deferred rows and new production-only screens. Do not claim 283 screens complete because files exist or routes render placeholders.
