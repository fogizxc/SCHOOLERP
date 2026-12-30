# Stitch Design Handoff

## Current repository import

The supplied Stitch package contains 283 canonical HTML screen references. The HTML-only package is merged into `main` at:

`design-reference/stitch-pages/stitch_premium_school_erp_system/<screen-folder>/code.html`

The current GitHub repository includes all **283** `code.html` files. It does not include the original full ZIP, the 283 per-screen screenshot PNGs, or the shared source image directory. Some HTML pages contain relative image references to files that have not been imported.

## Independent export findings

- 283 distinct HTML screens and 283 source screenshot references were identified in the source export audit.
- 0 byte-identical HTML pages.
- 573 source image files reduced to 288 unique image hashes; approximately 368.8 MB of repeated image data could be avoided in a full asset import.
- The repository stores the 283 HTML pages only; the image counts above describe the audited source package, not files currently available in GitHub.
- HTML pages are standalone Tailwind CDN prototype content. They do not contain production React/TypeScript source, package setup, backend API contracts, or production persistence.
- Approximately 4,810 exported relative navigation references do not resolve against the actual folder-specific `code.html` paths.
- The supplied source screenshots were desktop-oriented; mobile behavior must be implemented and tested independently.
- The Stitch design-system document references component source files that were not part of the exported package.

## Use rules

1. Treat every exported `code.html` as an untrusted visual/workflow reference only. Do not ship it or its scripts as the production application.
2. Inspect the HTML as text by default. Do not execute/serve it or open it in a normal network-enabled browser. If a visual preview is essential, use a disposable isolated browser/container with network access disabled.
3. Do not treat its conventional filename links as real routes or authorization checks.
4. Use `docs/audit/source-screen-inventory.csv.gz` as the authoritative panel-labelled inventory.
5. Use `docs/audit/source-internal-link-targets.csv` to understand the unresolved prototype link aliases.
6. Build a canonical screen manifest during frontend integration: stable screen ID, panel, module, title, source folder/path, screenshot path when available, production route, and implementation status.
7. Normalize screen navigation through that manifest. Production routes must be implemented in the React app and protected by server-side authorization.
8. Rebuild screens using shared React components, typed API contracts, and reusable primitives. Replace demo/sample data and placeholder interactions with real API behavior or explicit unavailable/disabled states.
9. Preserve the VidyaLedger design direction, but improve UX where justified by user testing, accessibility, responsive requirements, and workflow clarity.

## Visual design principles

- Pale blue-grey application background.
- White content surfaces.
- Deep navy primary actions.
- Subtle borders and restrained shadows.
- Rounded but not over-carded layouts.
- Clear typography, data density, and hierarchy.
- Accessible contrast and keyboard behavior.
- Responsive desktop, tablet, and mobile layouts.

Avoid generic AI dashboard patterns, gratuitous gradients, decorative animations, repeated cards without purpose, invented data, and duplicate controls.

## Role-specific UX

Do not force every panel into the same dashboard template:
- Software Owner: platform-level management.
- School Owner: school governance and configuration.
- Principal: academic decisions and exam operations.
- Vice Principal: delegated daily coordination.
- Account Manager: admission handover and identity provisioning.
- Accountant: accurate and auditable financial workflows.
- Teacher: classroom-first workflows.
- Student/Parent: simple self-service/family portals.
- Librarian: circulation and inventory workflows.
- Admission Officer: application pipeline.
- HR Manager: employee lifecycle.

The frontend route manifest must not become the authorization system. Server-side authorization is always authoritative.
