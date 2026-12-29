# Design Reference

The source Stitch archive is stitch_premium_school_erp_system.zip (283 canonical screens after optimization).

The archive is intentionally not committed here because it is large and repeats image assets. Keep it in a controlled artifact store or import it locally. Use docs/design/design-handoff.md for safe extraction, deduplication, route mapping, and UI reconstruction.

Once imported, add:
- screen-manifest.csv — canonical screen IDs, panels, modules, source folders, production routes, and implementation status.
- screenshots/ — deduplicated design snapshots or selected visual references.
- tokens/ — extracted design tokens and typography.
- components/ — only canonical reusable design references when useful.

Do not put exported standalone code.html pages in the production app runtime.
