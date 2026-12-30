#!/usr/bin/env python3
"""Validate and import the VidyaLedger Stitch design export.

The audit inventory has no panel column. Panel ownership is inferred only
from explicit folder prefixes/title labels; uncertain rows remain reviewable.
The HTML is retained as untrusted visual-reference material, never executed.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import re
import shutil
import stat
import sys
import unicodedata
import zipfile
from collections import defaultdict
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
    "Shared / unassigned": "SHR",
}

FOLDER_PANEL_PREFIXES = (
    ("01_auth", "Auth & Shared Access"),
    ("02_software_owner", "Software Owner"),
    ("03_school_owner", "School Owner"),
    ("04_principal", "Principal"),
    ("05_vice_principal", "Vice Principal"),
    ("06_account_manager", "Account Manager"),
    ("08_teacher", "Teacher"),
    ("09_student", "Student"),
    ("10_parent", "Parent"),
    ("11_librarian", "Librarian"),
    ("12_admission_officer", "Admission Officer"),
    ("13_hr_manager", "HR Manager"),
)

AUTH_FOLDERS = {
    "accept_onboarding_invite",
    "otp_mfa_verification",
    "reset_password",
    "access_denied_403",
    "switch_portal_role",
    "session_expired",
    "account_locked",
    "device_trust",
    "two_factor_setup",
}

# These first-generation general workspace pages appear to belong to the
# accounting/admin shell, but are marked medium confidence for review.
GENERAL_ACCOUNTING_FOLDERS = {
    "accountant_dashboard",
    "fees_billing",
    "students",
    "staff_admin",
    "expenses_payables",
    "accounting_banking",
    "payroll_processing",
    "platform_commission",
    "reports",
    "notifications",
    "settings",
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
    if not name or "\\" in name or name.startswith(("/", "\\")):
        raise ValueError(f"Unsafe path in ZIP: {name!r}")
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"Unsafe path in ZIP: {name!r}")

    # Reject non-canonical paths and Windows-specific path tricks as well as
    # POSIX traversal. The export is copied on multiple developer OSes.
    canonical_input = name[:-1] if name.endswith("/") else name
    if path.as_posix() != canonical_input:
        raise ValueError(f"Non-canonical ZIP path: {name!r}")
    reserved_names = {
        "CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }
    for part in path.parts:
        if ":" in part:
            raise ValueError(f"Drive/alternate-stream path is not permitted: {name!r}")
        if part.endswith((".", " ")):
            raise ValueError(f"Windows-ambiguous path component: {name!r}")
        if part.split(".", 1)[0].upper() in reserved_names:
            raise ValueError(f"Reserved Windows path component: {name!r}")
    return path


def infer_panel(folder: str, title: str) -> tuple[str, str]:
    """Return panel and confidence: explicit, inferred, medium, or review."""
    folder_l = folder.strip().lower()
    title_l = title.strip().lower()

    for prefix, panel in FOLDER_PANEL_PREFIXES:
        if folder_l.startswith(prefix):
            return panel, "explicit"

    if folder_l in AUTH_FOLDERS:
        return "Auth & Shared Access", "inferred"
    if folder_l.startswith("01_auth") or "sign in" in title_l or "otp & mfa" in title_l:
        return "Auth & Shared Access", "inferred"

    title_rules = (
        ("software owner", "Software Owner"),
        ("school owner", "School Owner"),
        ("principal portal", "Principal"),
        ("principal dashboard", "Principal"),
        ("vice principal", "Vice Principal"),
        ("account manager", "Account Manager"),
        ("accountant portal", "Accountant"),
        ("accountant dashboard", "Accountant"),
        ("teacher portal", "Teacher"),
        ("teacher dashboard", "Teacher"),
        ("student portal", "Student"),
        ("student dashboard", "Student"),
        ("parent portal", "Parent"),
        ("parent dashboard", "Parent"),
        ("librarian", "Librarian"),
        ("admission officer", "Admission Officer"),
        ("hr manager", "HR Manager"),
    )
    for marker, panel in title_rules:
        if marker in title_l:
            return panel, "inferred"

    if folder_l in GENERAL_ACCOUNTING_FOLDERS:
        return "Accountant", "medium"

    return "Shared / unassigned", "review"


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
                        help="screen_inventory.csv from the independent Stitch ZIP audit")
    parser.add_argument("--destination", type=Path,
                        default=Path("design-reference/stitch-source"))
    parser.add_argument("--manifest", type=Path,
                        default=Path("design-reference/screen-manifest.csv"))
    parser.add_argument("--assets-report", type=Path,
                        default=Path("design-reference/asset-inventory.csv"))
    parser.add_argument("--expected-screens", type=int, default=283)
    parser.add_argument("--max-total-uncompressed-mb", type=int, default=2500)
    parser.add_argument("--max-entry-mb", type=int, default=150)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    if not args.archive.is_file():
        raise FileNotFoundError(args.archive)
    if not args.inventory.is_file():
        raise FileNotFoundError(args.inventory)
    # Never overwrite an existing canonical route/implementation manifest.
    # Optional archive imports must write to a new, explicitly named audit file.
    if not args.verify_only and args.manifest.exists():
        raise FileExistsError(
            f"Manifest already exists and will not be overwritten: {args.manifest}. "
            "Choose a separate --manifest output path to preserve existing routes/status."
        )

    opener = gzip.open if args.inventory.suffix.lower() == ".gz" else open
    with opener(args.inventory, "rt", encoding="utf-8-sig", newline="") as handle:
        inventory = list(csv.DictReader(handle))

    required_columns = {"screen_folder", "html_path", "screen_title", "screenshot_path"}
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
    review_rows: list[dict[str, str]] = []
    normalized_rows: list[dict[str, str]] = []

    for row in inventory:
        folder = row["screen_folder"].strip()
        title = row["screen_title"].strip()
        if not folder:
            raise ValueError("Empty screen_folder in inventory")

        if row.get("panel", "").strip():
            panel = row["panel"].strip()
            if panel not in PANEL_PREFIX or panel == "Shared / unassigned":
                raise ValueError(f"Unknown/invalid explicit panel: {panel}")
            confidence = "explicit"
        else:
            panel, confidence = infer_panel(folder, title)

        screen_id = f"{PANEL_PREFIX[panel]}-{slug(folder)}"
        if screen_id in screen_ids:
            raise ValueError(f"Duplicate screen ID: {screen_id}")
        screen_ids.add(screen_id)

        html_path = str(safe_member_path(row["html_path"].strip()))
        screenshot_path = str(safe_member_path(row["screenshot_path"].strip()))
        if html_path in html_paths:
            raise ValueError(f"Duplicate HTML path: {html_path}")
        if screenshot_path in screenshot_paths:
            raise ValueError(f"Duplicate screenshot path: {screenshot_path}")
        html_paths.add(html_path)
        screenshot_paths.add(screenshot_path)
        panel_counts[panel] += 1

        item = {
            "screen_id": screen_id,
            "panel": panel,
            "panel_confidence": confidence,
            "module_or_folder": folder,
            "screen_title": title,
            "archive_html_path": html_path,
            "archive_screenshot_path": screenshot_path,
            "html_bytes": row.get("html_bytes", ""),
            "buttons": row.get("buttons", ""),
            "inputs": row.get("inputs", ""),
            "forms": row.get("forms", ""),
            "event_listeners": row.get("event_listeners", ""),
            "fetch_calls": row.get("fetch_calls", ""),
            "inline_images": row.get("inline_images", ""),
            "imported_html_path": "",
            "imported_screenshot_path": "",
            "proposed_route": f"/{slug(panel)}/{slug(folder)}",
            "status": "reference-only",
        }
        normalized_rows.append(item)
        if confidence in {"review", "medium"}:
            reason = (
                "Inferred from a legacy general-workspace folder; confirm ownership"
                if confidence == "medium"
                else "No unambiguous panel marker in folder or title"
            )
            review_rows.append({
                "screen_id": screen_id,
                "folder": folder,
                "title": title,
                "reason": reason,
            })

    with zipfile.ZipFile(args.archive, "r") as archive:
        # Apply metadata limits before decompression/CRC traversal. Running
        # testzip() first would spend CPU/IO on a zip bomb before rejecting it.
        infos = archive.infolist()
        if len(infos) > 10000:
            raise ValueError(f"Archive contains too many entries: {len(infos)}")

        total_uncompressed = 0
        normalized_names: set[str] = set()
        casefold_names: dict[str, str] = {}
        for info in infos:
            member_path = safe_member_path(info.filename)
            normalized_name = member_path.as_posix()
            if normalized_name in normalized_names:
                raise ValueError(f"Duplicate archive member path: {info.filename}")
            normalized_names.add(normalized_name)
            casefold_key = normalized_name.casefold()
            previous_name = casefold_names.get(casefold_key)
            if previous_name is not None and previous_name != normalized_name:
                raise ValueError(
                    f"Case-insensitive archive path collision: "
                    f"{previous_name!r} and {normalized_name!r}"
                )
            casefold_names[casefold_key] = normalized_name

            mode = info.external_attr >> 16
            file_type = stat.S_IFMT(mode)
            if stat.S_ISLNK(mode):
                raise ValueError(f"Symlink entry is not permitted: {info.filename}")
            if file_type not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise ValueError(f"Special filesystem entry is not permitted: {info.filename}")
            if info.flag_bits & 0x1:
                raise ValueError(f"Encrypted ZIP entry is not permitted: {info.filename}")
            if info.is_dir():
                if file_type not in (0, stat.S_IFDIR):
                    raise ValueError(f"ZIP directory has conflicting file type: {info.filename}")
                # Empty DEFLATED directory entries may have a small nonzero
                # compressed size even though they contain no uncompressed data.
                # Accept bounded compression overhead, but never directory payloads.
                if info.file_size != 0 or info.compress_size > 64 * 1024:
                    raise ValueError(f"Directory entry has payload or excessive overhead: {info.filename}")
                continue
            if file_type == stat.S_IFDIR:
                raise ValueError(f"ZIP file has conflicting directory type: {info.filename}")
            if info.file_size > args.max_entry_mb * 1024 * 1024:
                raise ValueError(f"Archive member exceeds size limit: {info.filename}")
            total_uncompressed += info.file_size
            if info.file_size and not info.compress_size:
                raise ValueError(f"Invalid zero-length compressed member: {info.filename}")
            if (
                info.file_size >= 1024 * 1024
                and info.file_size / max(info.compress_size, 1) > 1000
            ):
                raise ValueError(f"Suspicious compression ratio: {info.filename}")

        if total_uncompressed > args.max_total_uncompressed_mb * 1024 * 1024:
            raise ValueError(
                f"Archive expands beyond limit: {total_uncompressed} bytes"
            )

        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"ZIP integrity check failed at: {bad_member}")

        names = {info.filename for info in infos}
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

        html_entries = {
            info.filename for info in infos
            if not info.is_dir()
            and PurePosixPath(info.filename).parts[0] == export_root
            and PurePosixPath(info.filename).suffix.lower() in {".html", ".htm"}
        }
        screenshot_entries = {
            info.filename for info in infos
            if not info.is_dir()
            and PurePosixPath(info.filename).parts[0] == export_root
            and PurePosixPath(info.filename).name.lower() == "screen.png"
        }
        if html_entries != html_paths:
            raise ValueError(
                f"Expected exactly {args.expected_screens} inventoried HTML files; "
                f"archive has {len(html_entries)}, inventory has {len(html_paths)}"
            )
        if screenshot_entries != screenshot_paths:
            raise ValueError(
                f"Expected exactly {args.expected_screens} screen.png snapshots; "
                f"archive has {len(screenshot_entries)}, inventory has {len(screenshot_paths)}"
            )

        if not args.verify_only:
            if args.destination.is_symlink():
                raise ValueError(f"Destination must not be a symbolic link: {args.destination}")
            if args.destination.exists() and not args.destination.is_dir():
                raise NotADirectoryError(args.destination)
            if args.destination.exists() and any(args.destination.iterdir()):
                raise FileExistsError(
                    f"{args.destination} is not empty; remove it explicitly before importing again"
                )
            for member in sorted(names):
                if not member or member.endswith("/"):
                    continue
                member_path = safe_member_path(member)
                if member_path.parts[0] != export_root:
                    continue
                relative = Path(*member_path.parts[1:])
                if not relative.parts:
                    continue
                copy_member(archive, member, args.destination / relative)

        asset_hashes: dict[str, list[str]] = defaultdict(list)
        image_suffixes = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
        for member in sorted(names):
            path = PurePosixPath(member)
            if member and path.parts[0] == export_root and path.suffix.lower() in image_suffixes:
                asset_hashes[file_sha256(archive, member)].append(member)

    for item in normalized_rows:
        html_path = PurePosixPath(item["archive_html_path"])
        shot_path = PurePosixPath(item["archive_screenshot_path"])
        item["imported_html_path"] = str(args.destination / Path(*html_path.parts[1:]))
        item["imported_screenshot_path"] = str(args.destination / Path(*shot_path.parts[1:]))

    if not args.verify_only:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        with args.manifest.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(normalized_rows[0]))
            writer.writeheader()
            writer.writerows(normalized_rows)

        args.assets_report.parent.mkdir(parents=True, exist_ok=True)
        with args.assets_report.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["sha256", "duplicate_count", "archive_paths"])
            for digest, paths in sorted(asset_hashes.items()):
                writer.writerow([digest, len(paths), ";".join(paths)])

        review_path = args.manifest.with_name("screen-panel-review.csv")
        with review_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=["screen_id", "folder", "title", "reason"],
            )
            writer.writeheader()
            writer.writerows(review_rows)

    report = {
        "verified": True,
        "archive": str(args.archive),
        "inventory_screens": len(inventory),
        "html_files": len(html_paths),
        "screenshots": len(screenshot_paths),
        "archive_entries": len(infos),
        "unique_image_hashes": len(asset_hashes),
        "duplicate_image_paths": sum(max(0, len(v) - 1) for v in asset_hashes.values()),
        "panel_counts_inferred": dict(sorted(panel_counts.items())),
        "panel_assignments_needing_review": len(review_rows),
        "review_manifest": str(args.manifest.with_name("screen-panel-review.csv")),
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
