# Opus 5.6 Implementation Readiness Audit

Audit date: 2026-12-30  
Repository: fogizxc/SCHOOLERP  
Verified target branch: `main`  
Verified main commit: `600e52719a879589fe8129b382079b6c49db5731`  
Scope: live GitHub repository state, product specification, Stitch handoff, agent instructions, CI and first implementation readiness.

## Verdict

**NOT YET FULLY READY ON MAIN. READY TO START ISSUE #1 AFTER PR #10 IS MERGED AND MAIN BRANCH PROTECTION IS ENABLED. NOT READY FOR A FULL-ERP BUILD OR PRODUCTION.**

The repository has the complete requested set of 283 HTML-only design references, product specifications, agent instructions, and a bounded first implementation issue. PR #10 contains the second-pass corrections to the handoff, security-fixed package baseline, product-decision register, and importer validation; it is not merged yet. Opus should not start from `main` until PR #10 is reviewed/merged and main branch protection is active. The original Stitch ZIP and screenshots are not prerequisites for Issue #1.

The application itself has not been implemented. This audit is a repository/agent-readiness review, not an application security audit or penetration test.

## Follow-up handoff hardening — 2026-12-30

The latest PR #10 follow-up adds a feature-readiness gate register and a deterministic screen-manifest generator. It also corrects ADR-0002 to match the previously approved Argon2id and session requirements. The generator has synthetic regression tests in repository-preparation CI; it validates the authoritative 283-row compressed panel inventory, verifies each committed source HTML file and hash, creates stable IDs, leaves production routes unassigned, supports source-only --check after route metadata is edited, refuses to overwrite an existing manifest, and permits additional explicitly marked production-only screens while checking the 283 source rows separately. The manifest itself is not yet generated/committed; run `python scripts/generate_screen_manifest.py` from a clean checkout after PR #10 is merged.

The Better Auth documentation confirms its default is scrypt but exposes custom password hash/verify callbacks and documents an Argon2id example. ADR-0002 now requires that supported override and prohibits a silent scrypt fallback. This is still a specification requirement, not an implemented/authenticated proof. Existing credential migration must be explicit if credentials exist.

## Verified repository state

- PR [#9](https://github.com/fogizxc/SCHOOLERP/pull/9) merged the HTML-only import into `main` on 2026-12-29 at commit `600e52719a879589fe8129b382079b6c49db5731`.
- The merged tree contains exactly **283** files named `code.html` below `design-reference/stitch-pages/stitch_premium_school_erp_system/`. The tree contains 341 files total at the time of inspection.
- The 283 screen inventory and authoritative panel-labelled compressed inventory are committed. The screen-count CSV reports 7 Auth & Shared Access references and 12 ERP panels, totalling 283.
- The import is HTML-only. No original full Stitch ZIP, per-screen screenshot PNGs, or shared source image directory are present in the repository. Some HTML references local image assets that are therefore unavailable in GitHub.
- No `design-reference/screen-manifest.csv` or production route map exists yet.
- The exported relative-link audit reports approximately **4,810** relative link references that do not resolve to the folder-specific `code.html` layout. Prototype navigation must not be trusted as application routing.
- PR #10 hardens the optional Stitch ZIP importer so declared size/entry limits, duplicate/case-colliding paths, special files, and suspicious compression ratios are rejected before CRC/decompression scanning. It adds regression cases for duplicate ZIP paths and oversized members; these are importer tests only, not application security tests.
- The RLS design explicitly warns that custom GUC-based tenant context does not contain arbitrary SQL execution as the shared runtime role; parameterized SQL and injection tests remain mandatory.
- The repository contains product/architecture/security documentation, importer/preparation scripts, and four repository workflows. PR #10 additionally adds the Opus build execution playbook, module boundary contracts, threat model/control matrix, product adversarial test matrix, and screen integration runbook. It does not contain an application runtime, `package.json`, package lockfile, PostgreSQL migration set, API implementation, React frontend, or executable application test suite.
- PR #10 updates the starting baseline to Fastify 5.12.10, Better Auth/Drizzle adapter 1.7.32, Tailwind 4.3.5, Vitest 5.1.2, and Playwright 1.66.1. These remain proposed pins: revalidate stable status, peer compatibility and advisories before lockfile creation; documentation is not an installed/tested dependency graph.
- Issue [#1](https://github.com/fogizxc/SCHOOLERP/issues/1) is open and defines the first tenant-safe identity foundation.
- Issue #3 was closed for the completed HTML-only import scope. The original ZIP/screenshots/assets are not currently tracked as work; create a new issue only if they become necessary. They do not block Issue #1 or the backend foundation.

## CI evidence on current main commit

The workflow runs associated with commit `600e527...` completed successfully:
- Repository preparation check: passed.
- CodeQL: passed for **Python preparation tooling only**.
- Gitleaks: passed for repository history.
- OSV workflow: job succeeded, but the actual OSV scanner step was **skipped** because no dependency manifest/lockfile exists yet.

These are repository-preparation checks, not application tests or proof of application security. Application CI must add package installation from lockfile, typecheck, lint, build, unit tests, real-PostgreSQL integration/RLS tests, API authorization tests, migration validation, and later Playwright E2E/SAST/DAST.

## Repository protection status — blocker

- The live GitHub branch endpoint for `main` explicitly returned `protected: false`; protection is disabled and required status checks are off.
- The proposed ruleset JSON exists at `docs/ops/main-branch-ruleset.json`, but it has not been applied. A committed JSON file does not enforce anything.
- Apply it from a trusted local terminal using `bash scripts/configure-github-ruleset.sh`, then verify GitHub Settings → Rules → Rulesets shows **Protect main** as active and confirm the `main` API branch result reports `protected: true`.

## Ready now

- Exactly 12 ERP panels plus shared authentication.
- One school equals one campus; no branches.
- No transportation module.
- One school-wide attendance engine.
- Non-bypassable fee clearance for hall tickets.
- Automatic promotion after final result finalization; Principal-controlled RE decisions.
- Principal-issued TC with active-roster removal and history preservation.
- ZIP-only class result export with one combined PDF, one student per page.
- Tenant isolation and role/resource-scoped authorization requirements.
- First vertical slice, RED → GREEN → REFACTOR → VERIFY protocol, and security stop conditions.
- All 283 HTML-only design reference pages in GitHub.

## Authentication specification correction

The previous ADR-0002 text selected Better Auth's default scrypt hashing, which conflicted with the separately approved Argon2id requirement and the approved session lifetimes. This conflict is corrected in the latest handoff branch: Argon2id is mandatory through a documented Better Auth custom-hash interface and maintained implementation; staff sessions are 30m idle/12h absolute; platform-admin sessions are 15m idle/8h absolute; production uses __Host- cookies. This is a specification correction only. The implementation must prove exact library compatibility and behavior with integration tests before login is enabled. No application-level authentication evidence exists yet.

## Decisions that remain open

These decisions block the affected feature, not the first tenant-safety foundation:

| Area | Open decision or evidence needed | Affected work |
|---|---|---|
| Commission | Exact eligible transaction base and treatment of refunds, waivers, gateway fees, and taxes | Commission calculation |
| Data retention | Approve retention, archival, erasure, legal-hold and backup-expiry rules for student/guardian, HR, biometric, documents and logs | Production data lifecycle and privacy compliance |
| Staff provisioning | Who authorizes and provisions Accountant, Teacher, Librarian, Admission Officer, and HR Manager accounts | Staff onboarding |
| Academic policy | Grade/subject pass criteria, grace, supplementary exams, retention, timezone and year rollover | Results and promotion |
| Fee policy | Fee heads/installments included for each exam and cutoff date | Hall-ticket eligibility calculation |
| Biometrics | Supported device models, SDK/protocol, event format, enrollment and offline behavior | Real device integration |
| Communication | Email/WhatsApp provider, template and callback policy, secrets ownership | Credential notifications |
| Accounting/tax | Chart of accounts, accounting basis, GST/tax and statutory payroll treatment | Production finance/payroll |
| Admission | Display format/prefix/sequence and class capacity/section allocation rules; school-lifetime non-reuse is already approved | Admission numbering and student allocation |

The authoritative register is `docs/decisions/open-decisions.md`. Do not invent answers for financial, identity, legal/tax, privacy, role-authority, or irreversible student-lifecycle decisions.

## Required sequence

1. Merge PR #10 after review, apply/verify main branch protection, then start Issue #1 on a focused branch: minimal workspace, freshly verified lockfile, local PostgreSQL, auth/session integration, school membership, transaction-scoped tenant context, initial RLS and audited invitations.
2. Prove the acceptance tests with real PostgreSQL under the restricted runtime role. A mocked database or SQLite does not satisfy the RLS gate.
3. Add application CI and record the actual commands and outcomes. Enable JavaScript/TypeScript CodeQL once app code is committed; make OSV scan the actual resolved lockfile.
4. Resolve open product decisions before implementing the affected modules.
5. Implement the rest of the ERP as small tested vertical slices according to `docs/engineering/implementation-plan.md`.
6. Generate the canonical screen-to-production-route manifest and integrate HTML references incrementally with real API contracts. Do not trust prototype link targets or ship the HTML as the application.
7. Obtain original design screenshots/assets only if needed for visual reconstruction; that work is optional for Issue #1.
8. Before production, run the complete staging security plan, restore drills, load tests, and an independently scoped penetration test.

## Handoff completion boundary

The documentation/agent handoff can be considered complete only after PR #10 and its follow-up changes are merged, the screen manifest is generated and validated, main protection is active, and the live workflow state is rechecked. This still does not mean the ERP is built, secure, compliant or production-ready. The application foundation, feature implementation, security tests, operational drills and independent review remain implementation work.

## Latest PR #10 handoff state (2026-12-30)

The latest review-driven corrections also: place initial School Owner/Account Manager invitation activation in Stage 1; let independent work continue when a different feature in the same stage is blocked; require critical/high findings to be resolved rather than formally accepted; distinguish source screens from explicitly marked production-only manifest rows; enable JavaScript/TypeScript CodeQL once application source appears; and accept valid empty DEFLATED ZIP directories with bounded compressed overhead.

- PR #10 remains open and unmerged; the latest recorded head is `9b76da3e632537ddd8f37b64cd28bc1f0bfef2b7`.
- On that commit, repository preparation checks, Python CodeQL, Gitleaks and the OSV workflow job all completed successfully. The OSV scanner step was skipped because no dependency manifest or lockfile exists. CodeQL remains Python-only because no application TypeScript/JavaScript exists. These are not application-security checks.
- The live main branch protection state must be rechecked after PR review/merge; the latest previously verified endpoint was `protected: false`.

## Hard-gate conclusion

The first implementation block is sufficiently specified, but the repository is not fully hardened for an unreviewed direct start because PR #10 is still open and `main` is unprotected. Once those two repository gates are completed, Opus can begin Issue #1. Even then, only the first foundation slice—not the entire ERP—is ready to build. No claim of zero defects or zero vulnerabilities is possible before application implementation, real-PostgreSQL tests, full application CI, staging DAST, restore drills and independent penetration testing.
