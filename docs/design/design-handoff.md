# Stitch Design Handoff

## Source and status

The supplied Stitch export is a 283-screen design/prototype reference for VidyaLedger. The source archive is named stitch_premium_school_erp_system.zip.

Independent inspection found:
- 283 distinct HTML screens and 283 screen snapshots.
- No production React/TypeScript application source.
- No package manifest or backend API integration.
- HTML pages are standalone files named code.html in individual screen folders.
- Exported relative links use conventional screen filenames and do not map directly to the ZIP's code.html folder layout.
- 573 image files reduce to 288 unique image hashes; approximately 368.8 MB of repeated image data can be avoided.
- The design-system Markdown references component files not included in the archive.
- The supplied screenshots are desktop widths; mobile rendering is not independently verified by those images.

The export must be preserved as a reference artifact, not copied wholesale into the production app or served as the app.

## Import instructions

1. Keep the original archive outside the production source tree or in a controlled artifact store.
2. Extract to a local/reference workspace such as design-reference/stitch-source/ (do not commit the raw 260+ MB ZIP or repeated assets into normal Git history).
3. Deduplicate images by SHA-256 before importing; retain a mapping from original paths to canonical shared assets.
4. Generate/maintain a canonical route manifest with stable screen ID, panel, module, screen title, exported folder, screenshot path, production route, and implementation status.
5. Normalize prototype link targets through this manifest. Do not trust the exported relative links as real production routes.
6. Rebuild screens using shared React components and real API contracts. Keep HTML/PNG as visual references only.
7. Preserve the Payno-inspired VidyaLedger visual language, but improve UX when evidence justifies it.
8. Replace every sample/demo interaction with real API behavior or a clear unavailable/disabled state.

## Visual design principles

- Pale blue-grey application background.
- White content surfaces.
- Deep navy primary actions.
- Subtle borders and shadows.
- Rounded but not over-carded layouts.
- Clear typography, data density, and hierarchy.
- Accessible contrast and keyboard behavior.
- Responsive desktop, tablet, and mobile layouts.

Avoid generic AI-generated dashboard patterns, gratuitous gradients, repeated cards without purpose, pointless animation, invented data, and duplicate controls.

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
