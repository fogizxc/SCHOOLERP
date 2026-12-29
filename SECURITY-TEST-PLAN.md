# Security Test Plan

This plan is executed incrementally during development and as a release gate.

## Foundation tests
- Identity/session lifecycle and revocation.
- Active membership and role resolution.
- Tenant RLS for every tenant-owned table.
- Cross-tenant GET/POST/PATCH/DELETE, joins, counts, search, export, and worker tests.
- Pooled connection tenant-context isolation.
- Privilege escalation and forged tenant identifiers.

## School data and relationship tests
- Parent can access only linked children.
- Revoked guardian relationship removes access.
- Teacher can access only assigned classes/subjects and allowed records.
- Account Manager cannot grant permissions beyond approved templates.
- HR case and payroll privacy boundaries.
- Librarian access only to library scope and permitted student identifiers.

## Critical business logic tests
- Hall-ticket fee gate cannot be bypassed by role, query, API, batch action, stale cache, or prototype override.
- Waiver/discount changes eligibility only after committed ledger update.
- Payments/webhooks are signature-verified and idempotent.
- Admission number generation is unique under concurrency and never reuses retired numbers.
- Credential send/retry does not create duplicate active invitations.
- Exam seating has no duplicate student/seat, respects 2–6 class selection and room capacity, and does not reshuffle after publication.
- Final result finalization schedules automatic promotion once.
- RE cases require Principal decision and audit reason.
- TC-issued students cannot be promoted by delayed/retried jobs.
- Result ZIP contains one page per included student and only authorized school/class data.

## OWASP-style attack testing
Test for:
- Broken access control / IDOR / BOLA.
- Authentication and session weaknesses.
- SQL injection.
- Stored/reflected/DOM XSS.
- CSRF.
- SSRF.
- Path traversal and unsafe archive extraction.
- Insecure direct object storage access.
- Mass assignment.
- Request smuggling/security-header configuration as relevant to deployment.
- Rate-limit bypass and brute force.
- Race conditions and replay.
- Webhook forgery/replay.
- Sensitive data in logs/errors.
- CORS misconfiguration.
- File upload abuse.
- Dependency and supply-chain vulnerabilities.

## Tools
Select maintained versions at implementation time:
- Semgrep or equivalent SAST.
- Gitleaks secret scanning.
- OSV Scanner / npm audit for dependencies.
- Trivy for container and infrastructure scanning.
- OWASP ZAP for authorized staging DAST.
- Playwright for browser tests.
- Load testing tool (k6 or equivalent) for staging.
- Independent human penetration test before production.

A tool being installed is not evidence of coverage. Keep test cases and results.

## Safe execution
Use isolated local/staging environments and synthetic data. Explicitly authorize the target, scope, and limits before active testing. No destructive scans or uncontrolled load against production. Findings must be fixed and retested.
