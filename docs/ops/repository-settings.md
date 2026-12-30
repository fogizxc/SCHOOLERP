# Repository Operations and Security Settings

## Automated checks currently committed

- Repository preparation check: validates required product/agent documents, the 283-row inventory and panel totals, and the design importer using a synthetic ZIP. It also validates the checked-in HTML-only page tree against the inventory.
- CodeQL: currently scans Python preparation tooling only. Add JavaScript/TypeScript as soon as application code exists.
- Gitleaks: full-history secret scanning through the pinned `gacts/gitleaks` action.
- OSV-Scanner: workflow is configured to scan dependency manifests/lockfiles. Until a supported dependency manifest or lockfile is committed, the scan step is skipped; a successful workflow job in this state is not a dependency audit.
- Dependabot: weekly npm and GitHub Actions update proposals.

These workflows are not application security certification. Once application code exists, add CI for lockfile install, typecheck, lint, unit tests, real PostgreSQL integration/RLS tests, API authorization tests, migration validation, and build. Add Playwright E2E and staging DAST as their runtime environments become available.

## Main branch protection — verification required

The proposed ruleset is committed at `docs/ops/main-branch-ruleset.json`. The script to apply it is `scripts/configure-github-ruleset.sh`.

During the 2026-12-29 hard audit, the live GitHub branch endpoint returned `protected: false` for `main`; protection is disabled and required status checks are off. The proposed JSON file is not active protection. Treat this as a repository security blocker until an administrator applies and verifies the ruleset.

A repository administrator must apply the proposed ruleset and verify the live branch result. Do not begin a long implementation series on an unprotected `main`. From a trusted local terminal:

~~~bash
git clone https://github.com/fogizxc/SCHOOLERP.git
cd SCHOOLERP
gh auth login
bash scripts/configure-github-ruleset.sh
~~~

The proposed ruleset:
- targets `main` only;
- requires a pull request;
- rejects force-push and branch deletion;
- requires the repository-preparation, Python CodeQL, Gitleaks, and OSV workflow status checks;
- dismisses stale reviews and requires review threads to be resolved;
- does not require one approval because this repository currently has a single owner.

Once application CI is implemented, update the ruleset's required checks to include build, typecheck/lint, tests, migrations, and PostgreSQL/RLS verification. Do not require checks that do not yet exist.

## Other settings to verify

Open GitHub → Settings and verify:
- Actions are enabled for the repository.
- Dependabot security updates and alerts are enabled.
- Secret scanning and code scanning alerts are enabled where available.
- The correct main-branch ruleset is active.
- No personal access token, production credential, or cloud secret is committed.

Do not expose secrets to pull requests from untrusted forks. Prefer a managed secret store or appropriately scoped encrypted CI secrets. Never put production secrets in source control.
