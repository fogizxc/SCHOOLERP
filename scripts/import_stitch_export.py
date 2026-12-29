#!/usr/bin/env python3
"""Validate and import the VidyaLedger Stitch design export.

This imports visual reference files only. It does not turn prototype HTML into
production application code.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
import unicodedata
import zipfile
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath

PANEL_PREFIX = {
    "Auth & Shared Access": "AUTH",
    "Software Owner": "SWO",
    "School Owner": "SCH",
    "Principal": "PRI",
    "Vice Principal": "VP",
    "Account Manager": "AM",
    "Accountant": "ACC",
    "Teacher": "TCH",
    "Student": "STD",
    "Parent": "PAR",
    "Librarian": "LIB",
    "Admission Officer": "ADM",
    "HR Manager": "HR",
}


def slug(value: str) -> str:
    ascii_value = (
        unicodedata.normalize("NFKD", value)
        .encode("ascii", "ignore")
        .decode("ascii")
        .lower()
    )
    return re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")


def safe_member_path(name: str) -> PurePosixPath:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe path in ZIP: {name}")
    return path


def file_sha256(archive: zipfile.ZipFile, name: str) -> str:
    digest = hashlib.sha256()
    with archive.open(name) as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_member(archive: zipfile.ZipFile, member: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with archive.open(member) as source, destination.open("wb") as target:
        shutil.copyfileobj(source, target, length=8 * 1024 * 1024)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--inventory", required=True, type=Path,
                        help="screen_inventory.csv from the Stitch ZIP audit bundle")
    parser.add_argument("--destination", type=Path,
                        default=Path("design-reference/stitch-source"))
    parser.add_argument("--manifest", type=Path,
                        default=Path("design-reference/screen-manifest.csv"))
    parser.add_argument("--assets-report", type=Path,
                        default=Path("design-reference/asset-inventory.csv"))
    parser.add_argument("--expected-screens", type=int, default=283)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    if not args.archive.is_file():
        raise FileNotFoundError(args.archive)
    if not args.inventory.is_file():
        raise FileNotFoundError(args.inventory)

    with args.inventory.open("r", encoding="utf-8-sig", newline="") as handle:
        inventory = list(csv.DictReader(handle))

    required_columns = {
        "panel", "screen_folder", "html_path", "screen_title", "screenshot_path"
    }
    if not inventory or not required_columns.issubset(inventory[0]):
        raise ValueError(
            "Inventory must contain columns: " + ", ".join(sorted(required_columns))
        )
    if len(inventory) != args.expected_screens:
        raise ValueError(
            f"Expected {args.expected_screens} inventory rows; found {len(inventory)}"
        )

    screen_ids: set[str] = set()
    html_paths: set[str] = set()
    screenshot_paths: set[str] = set()
    panel_counts: dict[str, int] = defaultdict(int)

    for row in inventory:
        panel = row["panel"].strip()
        folder = row["screen_folder"].strip()
        if panel not in PANEL_PREFIX:
            raise ValueError(f"Unknown panel in inventory: {panel}")
        if not folder:
            raise ValueError("Empty screen_folder in inventory")
        screen_id = f"{PANEL_PREFIX[panel]}-{slug(folder)}"
        if screen_id in screen_ids:
            raise ValueError(f"Duplicate screen ID: {screen_id}")
        screen_ids.add(screen_id)
        html_path = str(safe_member_path(row["html_path"].strip()))
        screenshot_path = str(safe_member_path(row["screenshot_path"].strip()))
        if html_path in html_paths:
            raise ValueError(f"Duplicate HTML path: {html_path}")
        html_paths.add(html_path)
        screenshot_paths.add(screenshot_path)
        panel_counts[panel] += 1

    with zipfile.ZipFile(args.archive, "r") as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"ZIP integrity check failed at: {bad_member}")

        names = set(archive.namelist())
        missing_html = sorted(html_paths - names)
        missing_shots = sorted(screenshot_paths - names)
        if missing_html or missing_shots:
            raise ValueError(
                "Archive/inventory mismatch. "
                f"Missing HTML={len(missing_html)}, screenshots={len(missing_shots)}. "
                f"First missing HTML={missing_html[:3]}, screenshots={missing_shots[:3]}"
            )

        roots = {PurePosixPath(path).parts[0] for path in html_paths}
        if len(roots) != 1:
            raise ValueError(f"Expected one export root; found: {sorted(roots)}")
        export_root = next(iter(roots))

        all_files = [
            name for name in archive.namelist()
            if name and not name.endswith("/")
            and PurePosixPath(name).parts[0] == export_root
        ]

        if not args.verify_only:
            if args.destination.exists() and any(args.destination.iterdir()):
                if not args.overwrite:
                    raise FileExistsError(
                        f"{args.destination} is not empty; pass --overwrite to replace files"
                    )
            for member in all_files:
                member_path = safe_member_path(member)
                relative = Path(*member_path.parts[1:])
                if not relative.parts:
                    continue
                copy_member(archive, member, args.destination / relative)

        manifest_rows = []
        for row in inventory:
            panel = row["panel"].strip()
            folder = row["screen_folder"].strip()
            html_path = str(safe_member_path(row["html_path"].strip()))
            shot_path = str(safe_member_path(row["screenshot_path"].strip()))
            title = row["screen_title"].strip()
            production_route = f"/{slug(panel)}/{slug(folder)}"
            manifest_rows.append({
                "screen_id": f"{PANEL_PREFIX[panel]}-{slug(folder)}",
                "panel": panel,
                "module_or_folder": folder,
                "screen_title": title,
                "archive_html_path": html_path,
                "archive_screenshot_path": shot_path,
                "imported_html_path": str(args.destination / Path(*PurePosixPath(html_path).parts[1:])),
                "imported_screenshot_path": str(args.destination / Path(*PurePosixPath(shot_path).parts[1:])),
                "proposed_route": production_route,
                "status": "reference-only",
            })

        asset_hashes: dict[str, list[str]] = defaultdict(list)
        image_suffixes = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
        for member in all_files:
            if PurePosixPath(member).suffix.lower() in image_suffixes:
                asset_hashes[file_sha256(archive, member)].append(member)

    if not args.verify_only:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        with args.manifest.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(manifest_rows[0]))
            writer.writeheader()
            writer.writerows(manifest_rows)

        args.assets_report.parent.mkdir(parents=True, exist_ok=True)
        with args.assets_report.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["sha256", "duplicate_count", "archive_paths"])
            for digest, paths in sorted(asset_hashes.items()):
                writer.writerow([digest, len(paths), ";".join(paths)])

    report = {
        "verified": True,
        "archive": str(args.archive),
        "inventory_screens": len(inventory),
        "html_files": len(html_paths),
        "screenshots": len(screenshot_paths),
        "export_files": len(all_files),
        "unique_image_hashes": len(asset_hashes),
        "duplicate_image_paths": sum(max(0, len(v) - 1) for v in asset_hashes.values()),
        "panel_counts": dict(sorted(panel_counts.items())),
        "extracted": not args.verify_only,
        "manifest": str(args.manifest),
        "assets_report": str(args.assets_report),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
