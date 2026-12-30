# Security, Privacy, and Verification Requirements

Security is a product requirement, not a final checklist. This document defines a practical baseline. It does not claim the system is attack-proof.

## Security objectives

- Prevent cross-school data disclosure and modification.
- Prevent privilege escalation across panels and schools.
- Protect student, parent, staff, financial, identity, and document data.
- Maintain integrity of payments, fees, hall-ticket eligibility, marks, results, promotion, and TC history.
- Protect authentication sessions, invitation links, API credentials, and biometric integrations.
- Detect, audit, and respond to suspicious behavior.
- Recover reliably from data loss or infrastructure failure.

## Threat boundaries and assets

Treat these as high-value assets:
- School and user identities; school memberships and roles.
- Student and guardian personal records.
- Employee HR/payroll records.
- Attendance events and device credentials.
- Payment, fee, ledger, refund, commission, and payroll data.
- Examination marks, hall tickets, seating assignments, results, promotion, and TC records.
- Documents, report ZIPs/PDFs, and exports.
- Session cookies, invitation tokens, MFA secrets, API keys, webhook secrets, and storage credentials.

Trust boundaries include:
- Browser/mobile client ↔ API.
- Tenant A ↔ Tenant B.
- Panel role ↔ privileged approval action.
- API ↔ PostgreSQL.
- API ↔ object storage.
- API ↔ payment/WhatsApp/email providers.
- Biometric device ↔ device adapter.
- User action ↔ background worker.

## Mandatory controls

### Authentication and sessions
- Use a maintained auth library/provider; do not invent password/session cryptography.
- Hash passwords with Argon2id through Better Auth's documented custom password hash/verify callbacks and a maintained implementation, as required by ADR-0002. Do not silently use Better Auth's scrypt default. Validate parameters, runtime compatibility, memory/latency under concurrent login load, and migration/rehash behavior before enabling production login.
- Staff sessions: 30-minute idle timeout and 12-hour absolute lifetime; platform administrator sessions: 15-minute idle timeout and 8-hour absolute lifetime. Refresh must not extend absolute lifetime.
- Production browser cookies must use the __Host- prefix, Secure, HttpOnly, Path=/ and no Domain attribute; SameSite and CSRF/origin controls must match the deployment model.
- Use Secure, HttpOnly, SameSite cookies for browser sessions as applicable.
- Protect state-changing cookie-authenticated requests against CSRF.
- Enforce session rotation, expiration, revocation, login throttling, and recovery abuse protection.
- Require MFA for Software Owner and privileged school administrators; document policy for other roles.
- Use single-use, expiring invitation tokens stored as hashes where supported.
- Never log passwords, tokens, MFA secrets, full payment credentials, or biometric templates.

### Authorization
- Deny by default.
- Check identity, active school membership, role, resource relationship, and operation permission on the server for every protected action.
- Do not trust role, school ID, guardian relationship, or permissions submitted by the client.
- Account Manager uses approved role templates only; cannot grant arbitrary permissions.
- Parent access is relationship-based and revocable.
- Teacher access is scoped to assignments.
- HR/finance confidential records have explicit boundaries.
- Record critical authorization and administrative changes in audit history.

### Multi-tenancy and database
- PostgreSQL RLS on tenant-owned tables.
- Runtime DB role is not superuser and cannot bypass RLS.
- Tenant context comes from validated server-side membership, never a client-supplied tenant header.
- Use transaction-local tenant context and test pool reuse.
- RLS is default-deny when tenant context is absent.
- RLS driven by custom settings such as `app.user_id` and `app.school_id` is defense-in-depth against accidental unscoped queries, not an independent boundary against arbitrary SQL execution. A caller able to execute arbitrary SQL as the shared runtime role may be able to set custom GUC values. Prevent SQL injection with parameterized queries, strict query construction, least privilege and negative tests; never expose arbitrary SQL execution to request data.
- Test direct queries, joins, exports, workers, and storage metadata for cross-tenant leakage.
- Keep migrations separate from runtime DB credentials.
- Encrypt backups and test restores.

### Financial integrity
- Never use floating-point arithmetic for money.
- Verify payment provider signatures and event timestamps.
- Enforce idempotency for payment creation and webhook handling.
- Keep original transactions immutable; use reversals/adjustments.
- Reconcile payment state with ledger state.
- Never issue hall tickets based on a pending/initiated payment.
- The fee gate has no manual bypass.
- Do not hardcode tax rates, SaaS subscription fees, or commission eligibility assumptions that are not approved.

### File and document security
- Validate type, size, content, and authorization for every upload.
- Store objects privately; use random object keys and short-lived access URLs.
- Never accept arbitrary storage paths from users.
- Scan uploaded files where feasible.
- Prevent path traversal, zip bombs, malware payload execution, and cross-tenant object access.
- Keep generated report archives private and versioned.

### Integrations and secrets
- Store provider secrets encrypted or in a managed secret store.
- Never return secret values to clients after configuration.
- Verify and replay-protect webhooks.
- Apply timeouts, retries with backoff, and rate limits.
- Restrict outbound network destinations for server-side fetches to reduce SSRF risk.
- Keep biometric credentials separate per device and tenant.

### Audit and monitoring
- Record actor, school, action, object, timestamp, outcome, and correlation ID for sensitive actions.
- Audit logs must not contain secrets or unnecessary personal data.
- Monitor authentication failures, permission denials, cross-tenant attempts, bulk exports, financial anomalies, and integration failures.
- Restrict audit-log access and protect against alteration.

## Security verification matrix

Run these checks continuously as code appears:

| Layer | Required checks |
|---|---|
| Source | Typecheck, lint, Semgrep or equivalent SAST, secret scanning |
| Dependencies | Lockfile audit, OSV/npm audit, dependency review, license review |
| Containers/IaC | Trivy or equivalent image/config scanning when those assets exist |
| Database | Real PostgreSQL integration tests, RLS isolation tests, migration tests |
| API | AuthZ negative tests, schema validation, rate limits, IDOR/BOLA and mass-assignment tests |
| Browser | Playwright role and workflow tests; CSRF/XSS checks for relevant flows |
| DAST | OWASP ZAP baseline/passive scans against isolated staging; authenticated scans with synthetic accounts |
| Performance | Load and abuse tests against staging with agreed limits |
| Release | Threat-model review, backup restore, incident-response runbook, independent penetration test |

Use current OWASP ASVS and OWASP API Security Top 10 editions as verification references. Record the edition/version used when the security plan is baselined.

## Authorized penetration testing

“Every kind of hacking test” cannot be guaranteed by automation. Build a layered security program:
- SAST and dependency scanning on every PR.
- DAST on staging.
- Targeted manual abuse-case testing.
- Independent professional penetration test before production.
- Retest fixes and retain evidence.

Only test assets owned by VidyaLedger or explicitly authorized. Never run destructive or high-volume testing against production. Use synthetic school/student/payment data in test environments.

## Critical abuse cases that must be tested

- Tenant A changes URL/body/header IDs to access Tenant B.
- Parent guesses a sibling/unrelated student ID.
- Teacher accesses an unassigned class or another teacher's marks.
- Account Manager submits a privileged role or permission field.
- Student/parent accesses another user's hall ticket, results, or fees.
- Principal attempts hall-ticket fee override.
- Payment webhook is replayed, duplicated, forged, or arrives out of order.
- Concurrent requests create duplicate admission numbers, payments, invitations, promotions, or seats.
- Two students receive the same exam seat.
- Published seating is reshuffled by page reload.
- TC-issued student is promoted by a delayed job.
- Results change after publication without a version/audit trail.
- Malicious archive/upload attempts traverse storage boundaries.
- Background job runs without tenant context or under the wrong tenant.
- Session fixation, token replay, brute force, CSRF, XSS, SQL injection, SSRF, and rate-limit evasion.

## Release blockers

Any critical/high security issue, cross-tenant leakage, unauthorized privilege escalation, financial inconsistency, hall-ticket bypass, data-loss path, or failed restore test blocks production release.
