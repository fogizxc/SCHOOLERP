#!/usr/bin/env python3
"""Validate the VidyaLedger preparation repository without requiring app code."""
from __future__ import annotations

import csv
import gzip
import json
import re
import subprocess
import struct
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "docs/product/approved-invariants.md",
    "docs/product/functional-requirements.md",
    "docs/product/panel-responsibilities.md",
    "docs/product/workflow-ownership.md",
    "docs/permissions/permission-model.md",
    "docs/architecture/architecture-baseline.md",
    "docs/architecture/technology-baseline-sources.md",
    "docs/data/tenancy-and-data-protection.md",
    "docs/data/domain-data-map.md",
    "docs/api/api-contract-standards.md",
    "docs/engineering/implementation-protocol.md",
    "docs/engineering/implementation-plan.md",
    "docs/engineering/first-implementation-block.md",
    "docs/security/security-and-verification.md",
    "docs/testing/quality-gates.md",
    "docs/decisions/open-decisions.md",
    "docs/decisions/feature-readiness-gates.md",
    "docs/decisions/ADR-0001-modular-monolith.md",
    "docs/decisions/ADR-0002-authentication-provider.md",
    "docs/decisions/ADR-0003-postgres-tenant-isolation.md",
    "docs/decisions/ADR-0004-financial-data-integrity.md",
    "docs/decisions/ADR-0005-background-work-and-file-storage.md",
    "docs/decisions/ADR-0006-frontend-screen-integration.md",
    "docs/ops/main-branch-ruleset.json",
    "docs/ops/repository-settings.md",
    "docs/design/design-handoff.md",
    "docs/design/archive-import.md",
    "docs/audit/stitch-export-audit.md",
    "docs/audit/opus-readiness-audit.md",
    "docs/audit/source-screen-inventory.csv",
    "docs/audit/source-screen-inventory.csv.gz",
    "docs/audit/source-internal-link-targets.csv",
    "docs/audit/source-asset-deduplication.csv",
    "docs/agent/skills-registry.md",
    "docs/agent/OPUS-START-PROMPT.md",
    "docs/agent/INSTALL-SKILLS.md",
    "scripts/import_stitch_export.py",
    "scripts/generate_screen_manifest.py",
    "scripts/publish_stitch_export.sh",
    "scripts/configure-github-ruleset.sh",
    ".github/dependabot.yml",
    ".github/workflows/repository-preparation.yml",
    ".github/workflows/codeql.yml",
    ".github/workflows/secret-scan.yml",
    ".github/workflows/osv-scanner.yml",
]


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def has_application_source(root: Path) -> bool:
    source_suffixes = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
    ignored_parts = {"node_modules", "dist", "build", ".git", "coverage"}
    for directory in ("apps", "packages"):
        base = root / directory
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix.lower() in source_suffixes and not (set(path.parts) & ignored_parts):
                return True
    return False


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

# Validate the actual exported audit inventory schema: it has no panel column.
inventory_path = ROOT / "docs/audit/source-screen-inventory.csv"
with inventory_path.open("r", encoding="utf-8-sig", newline="") as handle:
    inventory = list(csv.DictReader(handle))
required_inventory_columns = {
    "screen_folder", "html_path", "screen_title", "screenshot_path"
}
if not inventory or not required_inventory_columns.issubset(inventory[0]):
    fail("Committed source inventory does not match the actual Stitch audit CSV schema")
if len(inventory) != 283:
    fail(f"Expected 283 source inventory rows; found {len(inventory)}")
for field in ("screen_folder", "html_path", "screenshot_path"):
    values = [row[field] for row in inventory]
    if len(values) != len(set(values)):
        fail(f"Source inventory contains duplicate {field} values")

# Verify the 283 HTML reference pages actually committed to GitHub, not only
# the spreadsheet count. The inventory paths are relative to the Stitch root.
# The panel-labelled gzip inventory is authoritative. Load it before comparing
# committed source paths; the plain CSV is retained as a legacy audit view.
with gzip.open(ROOT / "docs/audit/source-screen-inventory.csv.gz", "rt", encoding="utf-8-sig", newline="") as handle:
    full_inventory = list(csv.DictReader(handle))
if len(full_inventory) != 283 or "panel" not in full_inventory[0] or "html_path" not in full_inventory[0]:
    fail("Authoritative compressed inventory must contain 283 rows, panel and html_path columns")
plain_paths = {row["html_path"] for row in inventory}
expected_html_paths = {row["html_path"] for row in full_inventory}
if plain_paths != expected_html_paths:
    fail("Plain and authoritative compressed inventory HTML path sets differ")

design_root = ROOT / "design-reference/stitch-pages"
actual_html_paths = {
    path.relative_to(design_root).as_posix()
    for path in design_root.rglob("code.html")
    if path.is_file()
} if design_root.is_dir() else set()
if len(actual_html_paths) != 283:
    fail(f"Expected 283 committed Stitch code.html pages; found {len(actual_html_paths)}")
missing_html = sorted(expected_html_paths - actual_html_paths)
unexpected_html = sorted(actual_html_paths - expected_html_paths)
if missing_html or unexpected_html:
    fail(
        "Committed Stitch HTML paths do not match the source inventory; "
        f"missing={missing_html[:5]}, unexpected={unexpected_html[:5]}"
    )

# Panel totals below are verified against the authoritative compressed inventory loaded above.
actual_panel_counts = {}
for row in full_inventory:
    actual_panel_counts[row["panel"]] = actual_panel_counts.get(row["panel"], 0) + 1
expected_panel_counts = {row["panel"]: int(row["screen_count"]) for row in panel_rows}
if actual_panel_counts != expected_panel_counts:
    fail(f"Authoritative inventory panel counts mismatch: {actual_panel_counts}")


attrs = (ROOT / ".gitattributes").read_text(encoding="utf-8")
if "design-reference/archives/*.zip filter=lfs" not in attrs:
    fail("Original Stitch ZIP is not configured for Git LFS")
for extension in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
    if f"design-reference/stitch-source/**/*{extension} filter=lfs" not in attrs:
        fail(f"Design image extension {extension} is not configured for Git LFS")

# Check relative links in README only; deeper docs may intentionally describe external paths.
readme = (ROOT / "README.md").read_text(encoding="utf-8")
for target in re.findall(r"\]\(\./([^) \t]+)\)", readme):
    if not (ROOT / target).exists():
        fail(f"README local link target does not exist: {target}")

# The canonical manifest must retain all source references while permitting
# explicitly marked production-only screens. IDs remain unique across both.
manifest = ROOT / "docs/design/screen-manifest.csv"
if manifest.is_file():
    with manifest.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    ids = [row["screen_id"] for row in rows]
    source_rows = [row for row in rows if row.get("source_kind") == "stitch-reference"]
    if len(source_rows) != 283 or len(ids) != len(set(ids)):
        fail("Canonical screen manifest must retain 283 source rows and globally unique IDs")
    if any(row["route_status"] == "unassigned" and row["production_route"] for row in rows):
        fail("Unassigned manifest rows must not claim production routes")
    subprocess.run([sys.executable, str(ROOT / "scripts/generate_screen_manifest.py"), "--check"], check=True)
else:
    print("NOTICE: generate docs/design/screen-manifest.csv with scripts/generate_screen_manifest.py")

subprocess.run(
    [sys.executable, "-m", "py_compile", str(ROOT / "scripts/import_stitch_export.py"), str(ROOT / "scripts/generate_screen_manifest.py")],
    check=True,
)
subprocess.run(["bash", "-n", str(ROOT / "scripts/publish_stitch_export.sh")], check=True)
subprocess.run(["bash", "-n", str(ROOT / "scripts/configure-github-ruleset.sh")], check=True)

# The main ruleset is an executable JSON payload. Verify it protects main and
# requires the real status-check names from the committed workflows.
with (ROOT / "docs/ops/main-branch-ruleset.json").open(encoding="utf-8") as handle:
    ruleset = json.load(handle)
if ruleset.get("target") != "branch" or "refs/heads/main" not in ruleset["conditions"]["ref_name"]["include"]:
    fail("Main branch ruleset must target refs/heads/main")
required_contexts = {
    entry["context"]
    for rule in ruleset["rules"] if rule["type"] == "required_status_checks"
    for entry in rule["parameters"]["required_status_checks"]
}
expected_contexts = {
    "Validate Opus handoff and design importer",
    "Analyze Python tooling",
    "Scan repository history for secrets",
    "Dependency vulnerability scan (OSV)",
}
if required_contexts != expected_contexts:
    fail(f"Ruleset required status contexts mismatch: {required_contexts}")

# Security workflow policy: Gitleaks must not require a paid license,
# CodeQL is Python-only until the TypeScript application exists, and OSV
# must skip only when no dependency lockfile has been created yet.
if (ROOT / ".github/workflows/dependency-review.yml").exists():
    fail("Dependency Review is disabled because the repository feature is unavailable; use OSV-Scanner")

publisher_script = (ROOT / "scripts/publish_stitch_export.sh").read_text(encoding="utf-8")
if 'EXPECTED_ARCHIVE_BYTES="409366976"' not in publisher_script:
    fail("Stitch publisher must reject any archive that is not the exact 409,366,976-byte original")

osv_workflow = (ROOT / ".github/workflows/osv-scanner.yml").read_text(encoding="utf-8")
if "No dependency lockfile exists yet" not in osv_workflow or "if: steps.deps.outputs.present == 'true'" not in osv_workflow:
    fail("OSV workflow must clearly skip only until a dependency lockfile exists")
if not re.search(r"ghcr\.io/google/osv-scanner@sha256:[0-9a-f]{64}", osv_workflow):
    fail("OSV scanner container must be pinned by image digest")

gitleaks_workflow = (ROOT / ".github/workflows/secret-scan.yml").read_text(encoding="utf-8")
if "gacts/gitleaks@" not in gitleaks_workflow or "gitleaks/gitleaks-action@" in gitleaks_workflow:
    fail("Use the MIT-licensed, no-license-key Gitleaks action")

codeql_workflow = (ROOT / ".github/workflows/codeql.yml").read_text(encoding="utf-8")
if "languages: python" not in codeql_workflow:
    fail("CodeQL must scan current Python sources")
configured_language_lines = [
    line.split("#", 1)[0]
    for line in codeql_workflow.splitlines()
    if re.match(r"^\s*languages\s*:", line)
]
javascript_typescript_enabled = any(
    re.search(r"\bjavascript-typescript\b", line)
    for line in configured_language_lines
)
app_source_exists = has_application_source(ROOT)
if javascript_typescript_enabled and not app_source_exists:
    fail("Enable JavaScript/TypeScript CodeQL only after application source exists")
if app_source_exists and not javascript_typescript_enabled:
    fail("Enable JavaScript/TypeScript CodeQL when apps/ or packages/ contains application source")

# All GitHub Actions used by this repository must be pinned to a full commit SHA.
for workflow in (ROOT / ".github/workflows").glob("*.yml"):
    text = workflow.read_text(encoding="utf-8")
    for action_ref in re.findall(r"uses:\s*[^\s@]+@([^\s]+)", text):
        if not re.fullmatch(r"[0-9a-f]{40}", action_ref):
            fail(f"GitHub Action is not pinned to a full SHA: {workflow.name}: {action_ref}")

subprocess.run(
    [sys.executable, str(ROOT / "scripts/import_stitch_export.py"), "--help"],
    check=True,
    stdout=subprocess.DEVNULL,
)

# Verify the CodeQL language guard can transition when application source appears.
with tempfile.TemporaryDirectory(prefix="vidyaledger-codeql-test-") as source_test_dir:
    source_root = Path(source_test_dir)
    if has_application_source(source_root):
        fail("Synthetic source tree should initially contain no application source")
    synthetic_ts = source_root / "apps/api/src/index.ts"
    synthetic_ts.parent.mkdir(parents=True)
    synthetic_ts.write_text("export const health = true;\\n", encoding="utf-8")
    if not has_application_source(source_root):
        fail("CodeQL source detection failed to recognize TypeScript application code")

# End-to-end importer smoke test using the same no-panel-column CSV shape.
with tempfile.TemporaryDirectory(prefix="vidyaledger-stitch-test-") as temp_dir:
    temp = Path(temp_dir)
    archive_path = temp / "fixture.zip"
    inventory_fixture = temp / "screen_inventory.csv"
    html_path = "fixture_root/08_teacher_dashboard/code.html"
    screenshot_path = "fixture_root/08_teacher_dashboard/screen.png"

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(html_path, "<!doctype html><title>Teacher Dashboard — Teacher Portal</title>")
        archive.writestr(screenshot_path, b"synthetic-test-image")

    with inventory_fixture.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "screen_folder", "html_path", "screen_title", "html_bytes",
                "screenshot_path", "buttons", "inputs", "forms",
                "event_listeners", "fetch_calls", "inline_images",
            ],
        )
        writer.writeheader()
        writer.writerow({
            "screen_folder": "08_teacher_dashboard",
            "html_path": html_path,
            "screen_title": "Teacher Dashboard — Teacher Portal",
            "html_bytes": "67",
            "screenshot_path": screenshot_path,
            "buttons": "0",
            "inputs": "0",
            "forms": "0",
            "event_listeners": "0",
            "fetch_calls": "0",
            "inline_images": "0",
        })

    output_dir = temp / "out"
    manifest_path = temp / "screen-manifest.csv"
    asset_path = temp / "asset-inventory.csv"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/import_stitch_export.py"),
            "--archive", str(archive_path),
            "--inventory", str(inventory_fixture),
            "--destination", str(output_dir),
            "--manifest", str(manifest_path),
            "--assets-report", str(asset_path),
            "--expected-screens", "1",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    if not (output_dir / "08_teacher_dashboard/code.html").is_file():
        fail("Importer smoke test did not extract the HTML file")
    if not (output_dir / "08_teacher_dashboard/screen.png").is_file():
        fail("Importer smoke test did not extract the screenshot")
    with manifest_path.open("r", encoding="utf-8-sig", newline="") as handle:
        smoke_rows = list(csv.DictReader(handle))
    if len(smoke_rows) != 1 or smoke_rows[0]["panel"] != "Teacher":
        fail("Importer smoke test did not infer the explicit Teacher panel")

    # An optional later archive import must not overwrite a canonical manifest
    # that may already contain production routes and implementation statuses.
    manifest_before = manifest_path.read_bytes()
    preserve_result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/import_stitch_export.py"),
            "--archive", str(archive_path),
            "--inventory", str(inventory_fixture),
            "--destination", str(temp / "out-preserve"),
            "--manifest", str(manifest_path),
            "--assets-report", str(temp / "asset-preserve.csv"),
            "--expected-screens", "1",
        ],
        text=True,
        capture_output=True,
    )
    if preserve_result.returncode == 0 or "Manifest already exists and will not be overwritten" not in preserve_result.stderr:
        fail("Importer did not refuse to overwrite an existing canonical screen manifest")
    if manifest_path.read_bytes() != manifest_before:
        fail("Importer modified an existing canonical screen manifest")

    # Repeat the same fixture using a gzip-compressed, panel-labeled inventory.
    gzip_inventory = temp / "screen_inventory.csv.gz"
    with inventory_fixture.open("r", encoding="utf-8-sig", newline="") as fixture_handle:
        fixture_rows = list(csv.DictReader(fixture_handle))
    with gzip.open(gzip_inventory, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fixture_rows[0].keys()))
        writer.writeheader()
        writer.writerow(fixture_rows[0])
    gzip_output = temp / "out-gzip"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/import_stitch_export.py"),
            "--archive", str(archive_path),
            "--inventory", str(gzip_inventory),
            "--destination", str(gzip_output),
            "--manifest", str(temp / "screen-manifest-gzip.csv"),
            "--assets-report", str(temp / "asset-inventory-gzip.csv"),
            "--expected-screens", "1",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    if not (gzip_output / "08_teacher_dashboard/code.html").is_file():
        fail("Importer gzip-inventory smoke test did not extract HTML")

    # Duplicate ZIP member names must be rejected before extraction.
    duplicate_archive = temp / "duplicate-members.zip"
    with zipfile.ZipFile(duplicate_archive, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(html_path, "<!doctype html><title>Teacher Dashboard</title>")
        archive.writestr(html_path, "<!doctype html><title>duplicate</title>")
        archive.writestr(screenshot_path, b"synthetic-test-image")
    duplicate_result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/import_stitch_export.py"),
            "--archive", str(duplicate_archive),
            "--inventory", str(inventory_fixture),
            "--destination", str(temp / "duplicate-out"),
            "--manifest", str(temp / "duplicate-manifest.csv"),
            "--assets-report", str(temp / "duplicate-assets.csv"),
            "--expected-screens", "1",
        ],
        text=True,
        capture_output=True,
    )
    if duplicate_result.returncode == 0 or "Duplicate archive member path" not in duplicate_result.stderr:
        fail("Importer did not reject duplicate ZIP member paths")

    # Declared expansion limits must be enforced before CRC/decompression work.
    oversized_archive = temp / "oversized-entry.zip"
    with zipfile.ZipFile(oversized_archive, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(html_path, "<!doctype html><title>Teacher Dashboard</title>")
        archive.writestr(screenshot_path, b"synthetic-test-image")
        archive.writestr("fixture_root/oversized.bin", b"X" * (2 * 1024 * 1024))
    # Corrupt the oversized member's compressed bytes. Metadata size validation
    # must reject it before testzip() reaches this invalid CRC/payload.
    with zipfile.ZipFile(oversized_archive, "r") as archive:
        oversized_info = archive.getinfo("fixture_root/oversized.bin")
        header_offset = oversized_info.header_offset
        with oversized_archive.open("r+b") as raw:
            raw.seek(header_offset + 26)
            name_length, extra_length = struct.unpack("<HH", raw.read(4))
            data_offset = header_offset + 30 + name_length + extra_length
            raw.seek(data_offset)
            first_byte = raw.read(1)
            raw.seek(data_offset)
            raw.write(bytes([first_byte[0] ^ 0xFF]))
    oversized_result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/import_stitch_export.py"),
            "--archive", str(oversized_archive),
            "--inventory", str(inventory_fixture),
            "--destination", str(temp / "oversized-out"),
            "--manifest", str(temp / "oversized-manifest.csv"),
            "--assets-report", str(temp / "oversized-assets.csv"),
            "--expected-screens", "1",
            "--max-entry-mb", "1",
        ],
        text=True,
        capture_output=True,
    )
    if oversized_result.returncode == 0 or "Archive member exceeds size limit" not in oversized_result.stderr:
        fail("Importer did not reject oversized ZIP members before CRC/decompression")

    # Directory entries can carry payload bytes in a crafted ZIP. Reject before
    # archive.testzip() can decompress their payload.
    payload_directory_archive = temp / "payload-directory.zip"
    with zipfile.ZipFile(payload_directory_archive, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(html_path, "<!doctype html><title>Teacher Dashboard</title>")
        archive.writestr(screenshot_path, b"synthetic-test-image")
        archive.writestr("fixture_root/payload-dir/", b"X" * (2 * 1024 * 1024))
    payload_directory_result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/import_stitch_export.py"),
            "--archive", str(payload_directory_archive),
            "--inventory", str(inventory_fixture),
            "--destination", str(temp / "payload-directory-out"),
            "--manifest", str(temp / "payload-directory-manifest.csv"),
            "--assets-report", str(temp / "payload-directory-assets.csv"),
            "--expected-screens", "1",
            "--max-entry-mb", "1",
        ],
        text=True,
        capture_output=True,
    )
    if payload_directory_result.returncode == 0 or "Directory entry has payload" not in payload_directory_result.stderr:
        fail("Importer did not reject payload-bearing directory entries during preflight")

    # A valid empty DEFLATED directory may have a small compressed representation.
    empty_directory_archive = temp / "empty-deflated-directory.zip"
    with zipfile.ZipFile(empty_directory_archive, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(html_path, "<!doctype html><title>Teacher Dashboard</title>")
        archive.writestr(screenshot_path, b"synthetic-test-image")
        archive.writestr("fixture_root/empty-dir/", b"")
    empty_directory_result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/import_stitch_export.py"),
            "--archive", str(empty_directory_archive),
            "--inventory", str(inventory_fixture),
            "--destination", str(temp / "empty-directory-out"),
            "--manifest", str(temp / "empty-directory-manifest.csv"),
            "--assets-report", str(temp / "empty-directory-assets.csv"),
            "--expected-screens", "1",
        ],
        text=True,
        capture_output=True,
    )
    if empty_directory_result.returncode != 0:
        fail("Importer rejected a valid empty DEFLATED directory entry")

    # Synthetic screen-manifest generator regression test.
    manifest_design_root = temp / "manifest-design"
    manifest_html_rel = "fixture_root/08_teacher_dashboard/code.html"
    manifest_html = manifest_design_root / manifest_html_rel
    manifest_html.parent.mkdir(parents=True)
    manifest_html.write_text("<!doctype html><title>Teacher Dashboard</title>", encoding="utf-8")
    manifest_inventory = temp / "manifest-inventory.csv.gz"
    with gzip.open(manifest_inventory, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["panel", "screen_folder", "html_path", "screen_title", "html_bytes"])
        writer.writeheader()
        writer.writerow({"panel": "Teacher", "screen_folder": "08_teacher_dashboard", "html_path": manifest_html_rel, "screen_title": "Teacher Dashboard", "html_bytes": str(manifest_html.stat().st_size)})
    manifest_counts = temp / "manifest-panel-counts.csv"
    with manifest_counts.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["panel", "screen_count"])
        writer.writeheader()
        writer.writerow({"panel": "Teacher", "screen_count": "1"})
        writer.writerow({"panel": "TOTAL", "screen_count": "1"})
    generated_manifest = temp / "generated-screen-manifest.csv"
    generator_args = [
        sys.executable, str(ROOT / "scripts/generate_screen_manifest.py"),
        "--inventory", str(manifest_inventory),
        "--panel-counts", str(manifest_counts),
        "--design-root", str(manifest_design_root),
        "--output", str(generated_manifest),
        "--expected-screens", "1",
    ]
    subprocess.run(generator_args, check=True, stdout=subprocess.DEVNULL)
    with generated_manifest.open("r", encoding="utf-8", newline="") as handle:
        generated_rows = list(csv.DictReader(handle))
    if len(generated_rows) != 1 or generated_rows[0]["panel"] != "Teacher":
        fail("Screen-manifest generator did not preserve authoritative panel metadata")
    if generated_rows[0]["production_route"] or generated_rows[0]["route_status"] != "unassigned":
        fail("Screen-manifest generator invented a production route")
    check_result = subprocess.run(generator_args + ["--check"], text=True, capture_output=True)
    if check_result.returncode != 0:
        fail("Screen-manifest generator --check failed on generated manifest")
    # Route/module/permission metadata is intentionally editable and must survive
    # source verification; the generator checks immutable source columns only.
    generated_rows[0]["module"] = "teaching"
    generated_rows[0]["production_route"] = "/teacher/dashboard"
    generated_rows[0]["route_status"] = "planned"
    production_only = dict(generated_rows[0])
    production_only.update({
        "screen_id": "prod-privacy-requests",
        "source_kind": "production-only",
        "panel": "Teacher",
        "source_path": "",
        "source_title": "Privacy Requests",
        "source_sha256": "",
        "source_bytes": "0",
        "module": "privacy",
        "production_route": "/school/privacy-requests",
        "route_status": "planned",
        "permission_policy": "privacy.requests.manage",
        "api_contract": "privacy.requests.list",
        "implementation_status": "not-started",
        "notes": "Production-only workflow; approved requirement, not a Stitch source screen.",
    })
    generated_rows.append(production_only)
    with generated_manifest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(generated_rows[0].keys()))
        writer.writeheader()
        writer.writerows(generated_rows)
    edited_check = subprocess.run(generator_args + ["--check"], text=True, capture_output=True)
    if edited_check.returncode != 0:
        fail("Screen-manifest --check did not preserve route metadata or explicitly marked production-only rows")
    overwrite_result = subprocess.run(generator_args, text=True, capture_output=True)
    if overwrite_result.returncode == 0 or "Refusing to overwrite existing manifest" not in overwrite_result.stderr:
        fail("Screen-manifest generator did not refuse to overwrite an existing manifest")

print("PASS: repository preparation checks")
print("PASS: 12 ERP panels + Auth; 283 source inventory rows")
print("PASS: Stitch importer end-to-end smoke test")
print("NOTE: this checks the handoff/importer only; it does not test an application runtime.")
