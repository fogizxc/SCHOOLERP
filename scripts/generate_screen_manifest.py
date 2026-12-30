#!/usr/bin/env python3
"""Generate a safe, deterministic inventory manifest for VidyaLedger's 283 Stitch references."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import os
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INVENTORY = ROOT / "docs/audit/source-screen-inventory.csv.gz"
DEFAULT_PANEL_COUNTS = ROOT / "design-reference/panel-screen-counts.csv"
DEFAULT_DESIGN_ROOT = ROOT / "design-reference/stitch-pages"
DEFAULT_OUTPUT = ROOT / "docs/design/screen-manifest.csv"
FIELDS = [
    "screen_id", "source_kind", "panel", "source_path", "source_title", "source_sha256",
    "source_bytes", "module", "production_route", "route_status",
    "permission_policy", "api_contract", "implementation_status", "notes",
]


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_rows(path: Path) -> list[dict[str, str]]:
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def slug(value: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return value or "screen"


def build_rows(inventory_path: Path, panel_counts_path: Path, design_root: Path, expected: int) -> list[dict[str, str]]:
    inventory = load_rows(inventory_path)
    if len(inventory) != expected:
        fail(f"Expected {expected} inventory rows; found {len(inventory)}")
    required = {"panel", "screen_folder", "html_path", "screen_title"}
    if not inventory or not required.issubset(inventory[0]):
        fail("Authoritative inventory must contain panel, screen_folder, html_path and screen_title")

    counts = load_rows(panel_counts_path)
    expected_counts = {
        row["panel"]: int(row["screen_count"])
        for row in counts if row.get("panel") and row["panel"] != "TOTAL"
    }
    totals = [row for row in counts if row.get("panel") == "TOTAL"]
    if not expected_counts or len(totals) != 1 or int(totals[0]["screen_count"]) != expected:
        fail("Panel-count file must contain panel rows and one matching TOTAL row")

    actual_counts = Counter(row["panel"] for row in inventory)
    if dict(actual_counts) != expected_counts:
        fail(f"Panel counts differ from authoritative panel-count file: {dict(actual_counts)}")

    seen_paths: set[str] = set()
    seen_folders: set[str] = set()
    result: list[dict[str, str]] = []
    for row in inventory:
        relative = PurePosixPath(row["html_path"])
        if relative.is_absolute() or ".." in relative.parts or "\\" in row["html_path"]:
            fail(f"Unsafe inventory path: {row['html_path']}")
        if relative.name != "code.html":
            fail(f"Inventory entry is not a code.html reference: {row['html_path']}")
        path_key = relative.as_posix()
        if path_key in seen_paths or row["screen_folder"] in seen_folders:
            fail(f"Duplicate screen path or folder: {path_key}")
        seen_paths.add(path_key)
        seen_folders.add(row["screen_folder"])

        source = design_root.joinpath(*relative.parts)
        if source.is_symlink():
            fail(f"Source HTML must not be a symlink: {row['html_path']}")
        try:
            resolved = source.resolve(strict=True)
            resolved.relative_to(design_root.resolve(strict=True))
        except (FileNotFoundError, ValueError, OSError):
            fail(f"Source HTML missing or escapes design root: {row['html_path']}")
        if not resolved.is_file():
            fail(f"Source HTML is not a regular file: {row['html_path']}")
        data = resolved.read_bytes()
        if row.get("html_bytes") and int(row["html_bytes"]) != len(data):
            fail(f"Source byte count differs from inventory: {row['html_path']}")

        digest = hashlib.sha256(data).hexdigest()
        screen_id = "vl-" + slug(row["screen_folder"]) + "-" + hashlib.sha256(path_key.encode()).hexdigest()[:8]
        result.append({
            "screen_id": screen_id,
            "source_kind": "stitch-reference",
            "panel": row["panel"],
            "source_path": path_key,
            "source_title": row["screen_title"],
            "source_sha256": digest,
            "source_bytes": str(len(data)),
            "module": "",
            "production_route": "",
            "route_status": "unassigned",
            "permission_policy": "",
            "api_contract": "",
            "implementation_status": "not-started",
            "notes": "Untrusted visual reference only; route, API and permission mapping require implementation review.",
        })

    ids = [row["screen_id"] for row in result]
    if len(ids) != len(set(ids)):
        fail("Stable screen ID collision detected")
    return result


def write_manifest(path: Path, rows: list[dict[str, str]]) -> None:
    if path.exists():
        fail(f"Refusing to overwrite existing manifest: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", newline="", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temp_name = handle.name
            writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
            handle.flush()
            os.fsync(handle.fileno())
        # A hard-link publish is atomic and fails if another process created the
        # destination after the initial existence check; never clobber route edits.
        os.link(temp_name, path)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)


def check_manifest(path: Path, rows: list[dict[str, str]], panel_counts_path: Path) -> None:
    if not path.is_file():
        fail(f"Manifest does not exist: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            fail("Manifest is missing required columns")
        existing = list(reader)

    source_rows = [row for row in existing if row.get("source_kind") == "stitch-reference"]
    production_rows = [row for row in existing if row.get("source_kind") == "production-only"]
    unknown_rows = [row for row in existing if row.get("source_kind") not in {"stitch-reference", "production-only"}]
    if unknown_rows:
        fail("Manifest contains an unknown source_kind")
    if len(source_rows) != len(rows):
        fail(f"Manifest must retain all {len(rows)} source references; found {len(source_rows)}")
    all_ids = [row.get("screen_id", "") for row in existing]
    if not all(all_ids) or len(all_ids) != len(set(all_ids)):
        fail("Manifest screen IDs must be non-empty and unique across source and production-only rows")

    immutable = ("screen_id", "source_kind", "panel", "source_path", "source_title", "source_sha256", "source_bytes")
    for index, (actual, expected) in enumerate(zip(source_rows, rows, strict=True), start=1):
        if any(actual.get(field) != expected[field] for field in immutable):
            fail(f"Manifest source metadata changed at source row {index}; review and update intentionally")

    allowed_panels = {row["panel"] for row in load_rows(panel_counts_path) if row.get("panel") and row["panel"] != "TOTAL"}
    for index, row in enumerate(existing, start=1):
        if row.get("panel") not in allowed_panels:
            fail(f"Unknown panel at manifest row {index}")
        if row.get("route_status") not in {"unassigned", "planned", "implemented", "deprecated"}:
            fail(f"Invalid route_status at manifest row {index}")
        if row.get("implementation_status") not in {"not-started", "in-progress", "tested", "shipped", "deferred"}:
            fail(f"Invalid implementation_status at manifest row {index}")
        if row.get("route_status") == "unassigned" and row.get("production_route"):
            fail(f"Unassigned manifest row {index} must not claim a production route")

    for index, row in enumerate(production_rows, start=1):
        if not row.get("source_title") or row.get("source_path") or row.get("source_sha256"):
            fail(f"Production-only row {index} must have a title and no source file/hash")
        if row.get("source_bytes") != "0" or not row.get("production_route"):
            fail(f"Production-only row {index} must declare zero source bytes and a production route")
        if row.get("route_status") == "unassigned":
            fail(f"Production-only row {index} must be planned, implemented or deprecated")

    print(f"PASS: {len(source_rows)} source references and {len(production_rows)} explicitly marked production-only rows verified")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, default=DEFAULT_INVENTORY)
    parser.add_argument("--panel-counts", type=Path, default=DEFAULT_PANEL_COUNTS)
    parser.add_argument("--design-root", type=Path, default=DEFAULT_DESIGN_ROOT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--expected-screens", type=int, default=283)
    parser.add_argument("--check", action="store_true", help="verify an existing manifest without writing")
    args = parser.parse_args()

    rows = build_rows(args.inventory, args.panel_counts, args.design_root, args.expected_screens)
    if args.check:
        check_manifest(args.output, rows, args.panel_counts)
    else:
        write_manifest(args.output, rows)
        print(f"Created {args.output} with {len(rows)} inventory rows; production routes remain unassigned.")


if __name__ == "__main__":
    main()
