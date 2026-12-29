# Import the Complete Stitch Export

The source ZIP is 409,366,976 bytes. It is above GitHub's regular-Git single-object limit, so it must be stored using Git LFS. GitHub documents a 2 GB per-file maximum for Git LFS on Free/Pro, with 10 GiB of included LFS storage and bandwidth on GitHub Free. Check current account usage before repeatedly downloading the archive.

## Files required locally

1. The complete original stitch_premium_school_erp_system.zip — do not use a truncated ChatGPT working copy.
2. The authoritative 283-row inventory is already committed as docs/audit/source-screen-inventory.csv.gz. It includes the explicit panel assignment for every screen and matches the exported panel totals exactly. A historical no-panel version remains as source-screen-inventory.csv.

## When the original ZIP is too large to attach in one piece

If you need to send the original ZIP through a file-upload interface with a per-file limit, split the original locally into 80 MiB parts. Do this to the original 409 MB ZIP, not to the truncated copy recovered in this session.

On macOS/Linux:

```bash
split -b 80m stitch_premium_school_erp_system.zip stitch-upload.part.
ls -lh stitch-upload.part.*
```

This should produce five parts (suffixes such as aa, ab, ac, ad, ae). Upload all parts together in the same conversation. They can be concatenated in lexical order, then the reconstructed ZIP must pass its CRC test and match the original byte size before import.

Do not rename or reorder the parts, recompress them, or split the already truncated file.

## Recommended: run the publisher

From a clean clone of this repository, after obtaining the complete ZIP:

```bash
bash scripts/publish_stitch_export.sh \
  /path/to/stitch_premium_school_erp_system.zip \
  docs/audit/source-screen-inventory.csv.gz
```

The script:
- checks that the working tree is clean and the ZIP is under 2 GiB;
- creates branch design/import-stitch-283-screens;
- stores the original ZIP with Git LFS;
- validates the ZIP CRC and confirms exactly 283 HTML screens and 283 screenshot images match the audit inventory;
- extracts the complete export under design-reference/stitch-source/;
- generates the canonical screen manifest, image hash inventory, and panel-review CSV;
- commits and pushes the branch, then opens a PR automatically if GitHub CLI (gh) is installed.

Review the PR before merging.

## Manual validation/extraction (without publishing)

Install Python 3.11+ (standard library only). Run:

```bash
python scripts/import_stitch_export.py \
  --archive /path/to/stitch_premium_school_erp_system.zip \
  --inventory docs/audit/source-screen-inventory.csv.gz \
  --expected-screens 283
```

This produces:
- design-reference/stitch-source/ — all files under the original Stitch export root, preserving relative paths.
- design-reference/screen-manifest.csv — 283 rows with exact approved panel labels, stable screen IDs, titles, source paths, proposed routes, and reference-only status.
- design-reference/screen-panel-review.csv — any panel mappings requiring human confirmation. With the authoritative inventory this should be empty.
- design-reference/asset-inventory.csv — SHA-256 image inventory and duplicate-path groups.

The importer exits non-zero if the archive is corrupt, if any screen or screenshot is missing, if unsafe paths or symlinks are present, if an entry exceeds configured size limits, if screen IDs/paths are duplicated, or if the inventory does not match exactly 283 screens.

## Git LFS notes

The repository .gitattributes tracks the original ZIP and exported image files through Git LFS. GitHub LFS stores a pointer in ordinary Git history and the binary object separately. The 409 MB ZIP is under the GitHub Free/Pro per-file LFS limit, but LFS storage and download bandwidth count against the repository owner's allowance.

## Important

- The code.html files are standalone visual prototypes, not the production React app.
- Proposed routes are planning identifiers only; they do not establish production API routes or authorization.
- The imported HTML is untrusted reference content. Do not execute it as production application code.
- The frontend must be rebuilt with shared React components and real API contracts.
- Never import prototype sample data as real school data.
