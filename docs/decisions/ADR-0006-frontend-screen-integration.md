# ADR-0006: Frontend Screen Integration and Design Reference

- Status: Accepted baseline; production routes are generated only after complete archive import.
- Date: 2026-12-29.

## Decision

- Use one React web application with shared layout and component foundations, not 12 separately deployed frontend applications.
- Separate each portal by authenticated role/workspace routing and server-authorized data, not by duplicate app bundles.
- The 283 Stitch exports are design/workflow references only. Rebuild production screens in React and connect them to real API contracts.
- Generate a canonical screen-manifest.csv from the verified full export; use stable IDs and route mappings.
- Do not use exported relative links as production links.
- Do not copy 283 standalone HTML pages into the runtime or serve them as the actual app.
- Extract design tokens and deduplicated assets, then build reusable page shells, tables, filters, forms, tabs, dialogs and navigation components where repeated patterns are real.
- Keep portal-specific interaction patterns where role workflows differ.
- Use the approved pale blue-grey background, white surfaces, deep navy primary actions and clear typography. Keep the design dense enough for school administration and responsive for tablet/mobile.
- Opus may make small evidence-based UX improvements but must preserve the approved product workflow and visual identity.

## Implementation constraints

- All data comes from validated API contracts, not embedded prototype arrays.
- Frontend permissions are usability hints; API authorization is authoritative.
- Every screen control maps to a real API operation or is explicitly disabled/removed with a clear reason.
- All pages implement appropriate loading, empty, validation, success, failure, retry and forbidden states.
- Route IDs and screen counts are checked against the source manifest; do not lose screens silently during consolidation.
- One canonical screen may consolidate tabs/drawers from the Stitch reference only when all represented workflows remain accessible and are documented in the screen manifest.
