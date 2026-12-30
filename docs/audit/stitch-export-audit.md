# Independent Stitch Export Audit

Inspection date: 2026-12-29
Source: stitch_premium_school_erp_system.zip
Status: reference audit; not production security certification.

## Inventory

- 283 distinct HTML screens.
- 283 screen snapshots.
- 283 unique page titles.
- 0 byte-identical HTML pages.
- 573 image files; 288 unique image hashes.
- Approximately 368.8 MB of repeated image bytes can be avoided.
- HTML is standalone Tailwind CDN prototype content; no React/TypeScript source, package manifest, backend calls, or production persistence was present in the export.
- 4,810 relative link references do not resolve against the ZIP's folder/code.html filesystem layout. Use a canonical manifest and route mapping.
- The Stitch design-system document points to component source files not present in the ZIP.
- The supplied screenshots are desktop widths; mobile rendering is not independently verified by those images.

## Panel counts in exported audit report

| Panel | Count |
|---|---:|
| Auth & Shared Access | 7 |
| Software Owner | 18 |
| School Owner | 22 |
| Principal | 39 |
| Vice Principal | 18 |
| Account Manager | 17 |
| Accountant | 38 |
| Teacher | 29 |
| Student | 21 |
| Parent | 21 |
| Librarian | 16 |
| Admission Officer | 18 |
| HR Manager | 19 |
| **Total** | **283** |

Counts are transcribed from the exported audit report; the repository's screen manifest should be the canonical route inventory after import.

## Product conflicts requiring correction

1. Hall-ticket prototype contains fee-gate modes/temporary overrides. These are prohibited. Fee clearance is a non-bypassable invariant.
2. Account Manager prototype includes broad role permission assignment. Account Manager must use approved role templates only; School Owner governs school permissions and Software Owner platform templates.
3. School Owner TC countersign queue is not approved as a mandatory gate. Principal issues TC; School Owner visibility may be informational/audit only.
4. Passing-student promotion must trigger automatically when final results are finalized. A Principal control can preview/reconcile/retry, not be a normal required trigger.
5. Parent identity should be per real guardian identity and reusable across children; support multiple guardians rather than forcing one login per family.
6. 1% commission eligible transaction scope is unresolved; do not assume online-only, extra SaaS license fee, or a hardcoded tax rate.

## What this audit does not prove

- It does not prove all UI controls work against a backend.
- It does not prove responsive behavior at mobile viewport sizes.
- It does not prove authentication, tenant isolation, authorization, financial integrity, backup recovery, or production security.
- It does not prove the system is penetration-tested or attack-proof.

Use these findings as implementation constraints, not as proof of production readiness.


## Current GitHub import status (verified 2026-12-29)

PR #9 merged the user's HTML-only design package into `main`. The repository tree now contains exactly 283 files named `code.html` under `design-reference/stitch-pages/`. The source screenshot and image counts above describe the independently audited export; those binary image assets are not part of the current HTML-only GitHub import. The production route manifest is still pending.

This does not alter the export finding: relative prototype navigation aliases do not map to the exported `code.html` folder structure. The HTML pages remain visual references only.
