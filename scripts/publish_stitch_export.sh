#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 /path/to/stitch_premium_school_erp_system.zip /path/to/screen_inventory.csv" >&2
  exit 2
fi

ARCHIVE="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
INVENTORY="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

if [[ -n "$(git status --porcelain)" ]]; then
  echo "Working tree is not clean. Commit or stash existing changes before importing." >&2
  exit 1
fi

if ! command -v git-lfs >/dev/null 2>&1; then
  echo "Git LFS is required. Install Git LFS and retry." >&2
  exit 1
fi

if [[ ! -f "$ARCHIVE" || ! -f "$INVENTORY" ]]; then
  echo "Archive or inventory file not found." >&2
  exit 1
fi

ARCHIVE_BYTES="$(wc -c < "$ARCHIVE" | tr -d ' ')"
EXPECTED_ARCHIVE_BYTES="409366976"
if [[ "$ARCHIVE_BYTES" != "$EXPECTED_ARCHIVE_BYTES" ]]; then
  echo "Wrong archive size: expected $EXPECTED_ARCHIVE_BYTES bytes; received $ARCHIVE_BYTES." >&2
  echo "Use the complete original ZIP. Do not publish a truncated or re-packed recovery copy." >&2
  exit 1
fi
if (( ARCHIVE_BYTES > 2147483648 )); then
  echo "Archive exceeds GitHub Free/Pro Git LFS per-file limit (2 GB)." >&2
  exit 1
fi

BRANCH="design/import-stitch-283-screens"
if git show-ref --verify --quiet "refs/heads/$BRANCH"; then
  echo "Branch $BRANCH already exists. Rename the branch in this script or remove it after reviewing." >&2
  exit 1
fi

git switch -c "$BRANCH"
git lfs install
mkdir -p design-reference/archives
cp "$ARCHIVE" design-reference/archives/stitch_premium_school_erp_system.zip
git lfs track "design-reference/archives/*.zip"

python3 scripts/import_stitch_export.py \
  --archive design-reference/archives/stitch_premium_school_erp_system.zip \
  --inventory "$INVENTORY" \
  --expected-screens 283

git add .gitattributes \
  design-reference/archives/stitch_premium_school_erp_system.zip \
  design-reference/stitch-source \
  design-reference/screen-manifest.csv \
  design-reference/screen-panel-review.csv \
  design-reference/asset-inventory.csv

git diff --cached --check
git diff --cached --stat

git commit -m "design: add complete Stitch export and 283 screen references"
git lfs push --all origin "$BRANCH"
git push -u origin "$BRANCH"

if command -v gh >/dev/null 2>&1; then
  gh pr create \
    --base main \
    --head "$BRANCH" \
    --title "Import complete VidyaLedger Stitch design reference" \
    --body "Adds the complete Stitch source ZIP through Git LFS, extracts all validated 283 screens and screenshots, and commits the canonical screen and asset manifests. The imported HTML remains reference-only; production UI must be rebuilt against real API contracts."
else
  echo
  echo "Push completed. Create a PR from $BRANCH to main:"
  echo "https://github.com/fogizxc/SCHOOLERP/compare/main...$BRANCH"
fi
