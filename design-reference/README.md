# Design Reference

## Imported reference pages

The repository contains **283 HTML-only Stitch references** under:

`design-reference/stitch-pages/stitch_premium_school_erp_system/<screen-folder>/code.html`

They were imported from the user's 283-page HTML package and merged into `main` through PR #9. The repository intentionally contains only the HTML pages from that package.

## Not included

- Original full Stitch ZIP archive.
- Per-screen screenshot PNG files.
- Shared image asset directory.
- Production route manifest.
- Production React components or backend integrations.

Some HTML files refer to relative image paths such as `images/image_1.png`; those source assets are not in this repository. The export also contains approximately 4,810 relative navigation references whose conventional HTML targets do not match the `<screen-folder>/code.html` paths.

## How to use these files

- Treat every `code.html` as untrusted visual/prototype reference material only.
- Do not serve these files as the production app, import their script into the app, or treat their links as real routes.
- Consult `docs/audit/source-screen-inventory.csv.gz` for the authoritative 283-row inventory with panel ownership.
- Consult `docs/audit/source-internal-link-targets.csv` for the known navigation-target mismatch.
- Rebuild production screens as React components with shared design primitives, typed API contracts, real server-side authorization, and explicit loading/empty/error/success/forbidden states.
- Generate a canonical screen-to-route manifest as part of frontend integration. Do not invent production routes from exported link aliases.

The full archive/assets import is optional for the first identity and tenant-isolation backend block. See `docs/design/archive-import.md` only if the source screenshots or original archive are later required.
