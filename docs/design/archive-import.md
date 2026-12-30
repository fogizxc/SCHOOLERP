# Optional: Import the Original Stitch Archive and Visual Assets

## Current state

The repository already contains the **283 HTML-only Stitch reference pages** under `design-reference/stitch-pages/`. That is sufficient to begin the backend foundation task in Issue #1.

The current repository does **not** contain the original Stitch ZIP, per-screen screenshot images, or the shared image directory. The HTML pages may contain relative references to assets that are not present. A production screen-to-route manifest has not yet been generated.

Do not run this archive-import workflow just to begin backend work. Use it only if the original screenshot/image assets or full source archive are needed for later frontend reconstruction.

## Important distinction

The existing `scripts/publish_stitch_export.sh` is a strict publisher for a particular full source archive. It enforces a fixed byte size of 409,366,976 bytes and expects the full HTML-plus-screenshot inventory. It is **not** the workflow for re-publishing the current HTML-only ZIP. Do not weaken its integrity checks or feed it the smaller HTML-only package.

The existing `scripts/import_stitch_export.py` also validates the full HTML-and-screenshot archive against the audit inventory; it is not required to consume the already committed HTML-only folder.

## If visual assets are needed later

1. Obtain the exact original source archive from the design owner.
2. Verify its provenance, byte size, ZIP integrity, and expected content before extraction. Do not assume an archive is complete from its filename.
3. Review Git LFS storage/bandwidth availability before storing a large original archive or image set.
4. Use a dedicated branch and the importer only after its expected archive size/content contract has been verified against the actual source.
5. Check that all 283 HTML paths and all 283 expected screenshot paths match the authoritative inventory.
6. Generate and review the screen manifest, asset hash inventory, and any panel-review output. The importer refuses to overwrite an existing manifest; choose a separate output path if a canonical route manifest already exists.
7. Keep imported HTML and screenshots as reference-only material, outside the production app runtime.
8. Review the exported navigation mismatch before building any local preview or production route map.

## Reference reports

- `docs/audit/source-screen-inventory.csv.gz` — authoritative 283-row inventory with panel ownership.
- `docs/audit/source-internal-link-targets.csv` — exported link aliases and their unresolved filesystem targets.
- `docs/audit/source-asset-deduplication.csv` — source image hash and duplication audit.
- `docs/design/design-handoff.md` — frontend reconstruction rules.
- GitHub Issue #3 — closed after the requested HTML-only import was completed. Create a new issue only if the original archive or screenshot/assets are later required.

## Safety

- Treat prototype HTML as untrusted content. Do not execute it as production application code.
- Do not import prototype sample data as real school data.
- Do not let route names or hidden/visible controls become the authorization system.
- All production actions must use real API contracts and server-side authorization.
