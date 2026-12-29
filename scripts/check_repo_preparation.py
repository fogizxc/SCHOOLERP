#!/usr/bin/env python3
"""Validate the VidyaLedger preparation repository without requiring app code."""
from __future__ import annotations

import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "docs/product/approved-invariants.md",
    "docs/product/panel-responsibilities.md",
    "docs/product/workflow-ownership.md",
    "docs/permissions/permission-model.md",
    "docs/architecture/architecture-baseline.md",
    "docs/data/tenancy-and-data-protection.md",
    "docs/engineering/implementation-protocol.md",
    "docs/engineering/implementation-plan.md",
    "docs/engineering/first-implementation-block.md",
    "docs/security/security-and-verification.md",
    "docs/testing/quality-gates.md",
    "docs/decisions/open-decisions.md",
    "docs/design/design-handoff.md",
    "docs/design/archive-import.md",
    "docs/audit/stitch-export-audit.md",
    "docs/audit/opus-readiness-audit.md",
    "docs/agent/skills-registry.md",
    "docs/agent/INSTALL-SKILLS.md",
    "scripts/import_stitch_export.py",
    "scripts/publish_stitch_export.sh",
]

def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)

missing = [path for path in REQUIRED if not (ROOT / path).is_file()]
if missing:
    fail("Missing required repository files: " + ", ".join(missing))

counts_path = ROOT / "design-reference/panel-screen-counts.csv"
with counts_path.open("r", encoding="utf-8-sig", newline="") as handle:
    counts = list(csv.DictReader(handle))

panel_rows = [row for row in counts if row["panel"] != "TOTAL"]
total_rows = [row for row in counts if row["panel"] == "TOTAL"]
if len(panel_rows) != 13:
    fail(f"Expected 12 ERP panels plus Auth in screen count inventory; found {len(panel_rows)} rows")
if sum(int(row["screen_count"]) for row in panel_rows) != 283:
    fail("Panel counts do not sum to 283")
if len(total_rows) != 1 or int(total_rows[0]["screen_count"]) != 283:
    fail("TOTAL row must be exactly 283")

attrs = (ROOT / ".gitattributes").read_text(encoding="utf-8")
if "design-reference/archives/*.zip filter=lfs" not in attrs:
    fail("Original Stitch ZIP is not configured for Git LFS")
for extension in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
    if f"design-reference/stitch-source/**/*{extension} filter=lfs" not in attrs:
        fail(f"Design image extension {extension} is not configured for Git LFS")

# Check relative links in README only; deeper docs may intentionally describe external paths.
readme = (ROOT / "README.md").read_text(encoding="utf-8")
for target in re.findall(r"\]\(\./([^)\s]+)\)", readme):
    if not (ROOT / target).exists():
        fail(f"README local link target does not exist: {target}")

# A generated manifest is expected only after the full archive import.
manifest = ROOT / "design-reference/screen-manifest.csv"
if manifest.is_file():
    with manifest.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    ids = [row["screen_id"] for row in rows]
    if len(rows) != 283 or len(ids) != len(set(ids)):
        fail("Imported screen manifest must contain 283 unique screen IDs")
else:
    print("NOTICE: screen-manifest.csv pending full Stitch archive import")

subprocess.run(
    [sys.executable, "-m", "py_compile", str(ROOT / "scripts/import_stitch_export.py")],
    check=True,
)
subprocess.run(["bash", "-n", str(ROOT / "scripts/publish_stitch_export.sh")], check=True)
subprocess.run(
    [sys.executable, str(ROOT / "scripts/import_stitch_export.py"), "--help"],
    check=True,
    stdout=subprocess.DEVNULL,
)

print("PASS: repository preparation checks")
print("PASS: 12 ERP panels + Auth; 283 audited screens")
print("PASS: import and publish scripts parse successfully")
print("NOTE: this checks the handoff only; it does not test an application runtime.")
