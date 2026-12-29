# Stitch Archive Recovery Status — 29 December 2026

This is a status report for the archive copy available in the ChatGPT working environment. It is **not** a replacement for the original 409 MB ZIP.

## Source integrity

| Item | Result |
|---|---:|
| Original upload size recorded in attachment metadata | 409,366,976 bytes |
| Local file available for inspection | 299,483,136 bytes |
| Difference | 109,883,840 bytes |
| ZIP central directory / CRC validation | Failed — truncated stream |

The incomplete local file was not committed to GitHub.

## Recovered content

| Content | Recovered |
|---|---:|
| Complete HTML screen files | 199 |
| Complete per-screen screenshots | 198 |
| Screens with both complete HTML and screenshot | 198 |
| HTML-only screen (its screenshot is truncated) | 1 |
| Screens absent from the local copy | 84 |
| Total screens in the authoritative inventory | 283 |

The recovered HTML and screenshots pass per-entry decompression/CRC validation. Supporting images were checked against the source asset SHA-256 audit; repeated images can be deduplicated.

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

Obtain the complete original ZIP. When upload per-file limits are an issue, split the original file into five 80 MiB parts and upload all parts together. Reconstruct the original, verify the exact byte size and ZIP CRC, then run the full import script.

See `docs/design/archive-import.md` and GitHub Issue #3.

**Do not treat the 199-page recovery as the final 283-screen import.**
