# Repository Operations and Security Settings

## Automated checks now committed

- Repository preparation check: validates required product/agent documents, the 283-screen inventory totals, and the design importer using a synthetic ZIP.
- CodeQL: Python static analysis on pushes, pull requests and weekly schedule. The repository currently has no JavaScript/TypeScript application source; enable `javascript-typescript` in CodeQL when the first application source files are committed.
- Gitleaks: full-history secret scanning through the MIT-licensed `gacts/gitleaks` action, avoiding the license-gated official action.
- OSV-Scanner: scans available source lockfiles and dependency manifests for known vulnerabilities using the pinned Google scanner image; no GitHub Advanced Security dependency-graph feature is required.
- Dependabot: weekly npm and GitHub Actions update proposals.

These workflows are not application security certification. Once the React/API application exists, add the actual unit, PostgreSQL integration/RLS, API authorization, Playwright E2E, SAST/DAST and migration checks to the required status-check set.

## Apply main branch protection

The connected GitHub integration can create/edit repository files and issues, but does not expose the ruleset write endpoint. The repository is owned by fogizxc and the current connection reports admin permission, so apply the ruleset from a trusted local terminal:

~~~bash
git clone https://github.com/fogizxc/SCHOOLERP.git
cd SCHOOLERP
gh auth login
bash scripts/configure-github-ruleset.sh
~~~

The ruleset:
- targets main only;
- requires a pull request before changes reach main;
- rejects force-push and branch deletion;
- requires the repository-preparation CI, CodeQL, Gitleaks and OSV-Scanner checks;
- dismisses stale reviews when a new commit is pushed;
- requires review threads to be resolved;
- does not require one approval because this repository currently has a single owner.

After the first runtime CI is added, update docs/ops/main-branch-ruleset.json and reapply the ruleset to require the app build, test and PostgreSQL/RLS checks too.

## Verify

Open GitHub → Settings → Rules → Rulesets and confirm Protect main is Active.

Also verify:
- Actions are enabled for the repository.
- Dependabot security updates and alerts are enabled.
- Secret scanning is enabled if available.
- Code scanning alerts are enabled.
- No personal access token or cloud secret is committed to the repository.

Do not store production secrets in GitHub Actions variables when a managed secret store or encrypted GitHub Actions secret is required. Never expose secrets to pull requests from untrusted forks.
