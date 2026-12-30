> **Historical note (2026-12-29):** This report records an earlier incomplete working-copy recovery and remains useful as provenance for that incident. It is not the current GitHub screen count. A later user-supplied HTML-only package was CRC-verified and merged through PR #9; `main` now contains all 283 `code.html` reference pages. The original full ZIP and source screenshots/assets remain absent from GitHub. The earlier 199-page recovery figures below must not be interpreted as the current repository state.

# Stitch Archive Recovery Status — 29 December 2026

This report distinguishes the original upload from the incomplete copies that could be materialized into the working environment. It is **not** a replacement for the original 409 MB ZIP.

## Source integrity

| Item | Result |
|---|---:|
| Original upload size recorded in attachment metadata | 409,366,976 bytes |
| Earlier materialized copy used for screen recovery | 299,483,136 bytes |
| Current raw materialized copy in the workspace | 293,257,216 bytes |
| Current copy's ZIP central-directory / CRC validation | Failed — truncated stream |

The two materialized copies do not have the original byte count and cannot be treated as complete. No corrupt/truncated copy has been committed to GitHub.

## Recovered screen package

The separately generated recovery archive `vidyaledger-stitch-recovered-199-pages.zip` is a valid ZIP (405 entries; CRC test passed). It was produced from the earlier 299,483,136-byte truncated copy.

| Content in that recovery snapshot | Recovered |
|---|---:|
| Complete HTML screen files | 199 |
| Complete per-screen screenshots | 198 |
| Screens with both complete HTML and screenshot | 198 |
| HTML-only screen (screenshot truncated) | 1 |
| Screens absent from that recovery snapshot | 84 |
| Total screens in the authoritative inventory | 283 |

Recovered HTML and screenshots pass per-entry decompression/CRC validation. The recovered archive is a partial reference package, not the complete 283-screen delivery. The current 293,257,216-byte materialized copy is shorter and was not used to regenerate that recovery package.

## Authoritative inventory

The full inventory with explicit panel ownership is committed as:

- `docs/audit/source-screen-inventory.csv.gz`

It has exactly 283 rows, the explicit `panel` field, and panel counts that match the approved exported totals:
- Auth & Shared Access: 7
- Software Owner: 18
- School Owner: 22
- Principal: 39
- Vice Principal: 18
- Account Manager: 17
- Accountant: 38
- Teacher: 29
- Student: 21
- Parent: 21
- Librarian: 16
- Admission Officer: 18
- HR Manager: 19

## Required completion step

Obtain the complete original ZIP from the user's source machine. When the upload interface's per-file limit is an issue, split the original file into five 80 MiB parts and upload all parts together. Reconstruct the original, verify the exact 409,366,976-byte size and ZIP CRC, then run the full import script.

See `docs/design/archive-import.md` and GitHub Issue #3.

**Do not treat the 199-page recovery as the final 283-screen import.**
