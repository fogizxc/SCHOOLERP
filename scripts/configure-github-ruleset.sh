#!/usr/bin/env bash
set -euo pipefail

REPOSITORY="fogizxc/SCHOOLERP"
RULESET_NAME="Protect main"
RULESET_FILE="docs/ops/main-branch-ruleset.json"

if ! command -v gh >/dev/null 2>&1; then
  echo "GitHub CLI (gh) is required. Install it from https://cli.github.com/." >&2
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "Authenticate gh with a token/account that has repository administration permission." >&2
  exit 1
fi

if [[ ! -f "$RULESET_FILE" ]]; then
  echo "Missing ruleset file: $RULESET_FILE" >&2
  exit 1
fi

existing_id="$(gh api "repos/$REPOSITORY/rulesets" --jq ".[] | select(.name == \\"$RULESET_NAME\\") | .id" | head -n 1 || true)"

if [[ -n "$existing_id" ]]; then
  echo "Updating existing ruleset $existing_id..."
  gh api --method PUT "repos/$REPOSITORY/rulesets/$existing_id" --input "$RULESET_FILE"
else
  echo "Creating main branch protection ruleset..."
  gh api --method POST "repos/$REPOSITORY/rulesets" --input "$RULESET_FILE"
fi

echo
echo "Ruleset applied. Verify it in:"
echo "https://github.com/$REPOSITORY/settings/rules"
