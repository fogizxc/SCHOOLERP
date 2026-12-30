# Threat Model and Security Control Matrix

Scope: planned VidyaLedger SaaS architecture and implementation controls. This is a design-time threat model, not a penetration-test report or proof that the application is secure.

## Assets

School records; student/guardian/staff identities and contacts; academic records, marks, seating and certificates; fee charges, receipts, ledger, payments and payroll; sessions, invitation tokens, API credentials and provider secrets; biometric device identifiers/events; private reports/exports/backups; audit trails; tenant configuration and platform administration.

## Trust boundaries

1. Browser/mobile client ↔ API.
2. Auth library ↔ identity/membership services.
3. Runtime API ↔ PostgreSQL restricted role.
4. Tenant A ↔ tenant B in shared infrastructure.
5. API ↔ email/WhatsApp/payment/biometric providers.
6. API/worker ↔ private object storage.
7. Developer/CI/release pipeline ↔ production configuration/secrets.
8. Admin/support operators ↔ school and platform data.

Assume client input is hostile, users may have multiple memberships, valid users may attempt horizontal/vertical escalation, provider callbacks may be replayed, and one application bug may expose multiple tenants.

## Threat/control matrix

| Threat | Required controls | Required evidence |
|---|---|---|
| BOLA/IDOR | Resource-scoped authorization on every read/write/export; tenant predicate in query | Known-ID cross-user/tenant tests, nested routes, counts and exports |
| Tenant spoofing | Tenant derived from authenticated session + active membership; reject forged claims; transaction-local context | Forged header/body/query/path and pool-reuse tests |
| RLS bypass / SQL injection | Runtime role non-owner, non-superuser, no BYPASSRLS; FORCE RLS where applicable; parameterized SQL; no unsafe raw SQL; separate migration role | Privilege assertions, injection tests, real PostgreSQL negative tests |
| Role escalation | Server-owned role templates/assignments; explicit grant authority; deny self-grant | Permission matrix and escalation-negative tests |
| Session theft/fixation | Maintained auth library; secure HttpOnly/SameSite cookies; Secure in production; rotation, expiry, revocation and CSRF controls | Cookie/config, revocation, expiry and CSRF tests |
| Credential abuse | Auth-library rate limits, generic auth errors, monitoring | Rate-limit and enumeration tests, alert evidence |
| Invitation replay/takeover | High-entropy token, hash at rest, purpose/recipient binding, atomic one-time consume, expiry and revocation | Replay, expiry, wrong-recipient and concurrent-redemption tests |
| Guardian mis-linking | Never merge by shared phone alone; explicit identity resolution and authorized link flow | Shared-phone distinct people; one guardian/multiple children; multiple guardians/child |
| Financial tampering | Append-only ledger, exact arithmetic, idempotency, verified webhooks and reconciliation | Duplicate webhook/retry, reversal, race and reconciliation tests |
| Hall-ticket fee bypass | Re-evaluate committed ledger at generation and download; no role/client/cache override | Negative tests for API, batch, stale cache and object access |
| File disclosure | Private bucket, tenant-bound metadata, authorization before signed URL, short TTL, size/type validation | Cross-tenant object ID and expired URL tests; bucket policy review |
| XSS / hostile design files | Rebuild React; output encoding; sanitize rich text; CSP; no raw HTML injection | XSS tests, static scan and CSP checks |
| CSRF/CORS abuse | Explicit origin allowlist; narrow credentialed CORS; CSRF/origin checks for cookie auth | Cross-origin negative tests |
| SSRF / unsafe uploads | Provider endpoint allowlist; block private/link-local/metadata IPs; safe redirects; upload limits and inspection | SSRF, traversal and polyglot upload tests |
| Background-job tenant escape | Validate immutable tenant job input; worker re-resolves ownership/authorization; isolated transaction context | Tampered job payload and worker tests |
| Audit/log leakage | Structured redaction; no passwords, tokens, payment secrets, raw biometric data or full sensitive payloads | Automated redaction tests and sample log review |
| Supply-chain compromise | Exact lockfile, dependency review, OSV/SCA, JS/TS CodeQL, secret scan, pinned CI actions and protected main | CI evidence, exception register and ruleset verification |
| Backup compromise/unusable restore | Encrypted off-site backups, restricted keys, approved retention and restore drills | Restore evidence, RPO/RTO and access review |
| Admin/support abuse | Least privilege, reason codes, audit and break-glass review | Admin audit review and permission tests |

## PostgreSQL tenant-isolation caveat

Custom PostgreSQL GUCs such as app.user_id and app.school_id are not secret capabilities. A principal able to execute arbitrary SQL as the shared runtime role can generally set custom GUC values. RLS using these values is defense-in-depth against accidental unscoped queries; it is not an independent boundary against arbitrary SQL execution or SQL injection.

Therefore parameterize all values; prohibit unsafe raw SQL in request paths unless narrowly reviewed and tested; keep runtime role non-owner, non-superuser and without BYPASSRLS; separate migration/owner credentials; set tenant context only after server-side membership validation; use transaction-local settings; test actual PostgreSQL with the restricted runtime role; review SECURITY DEFINER functions, search_path, grants and ownership.

Do not claim tenant isolation based on SQLite, mocks, unit tests alone or policy text without negative integration tests.

## Security gates

Before first deployment: threat model mapped to implemented routes; secrets managed outside source; TLS at network boundaries; database/storage least privilege; session/CSRF/CORS/rate limits verified; RLS and authorization tests pass on real PostgreSQL; file/export authorization verified; audit and redaction tests pass; dependency, CodeQL, secret and container scans pass.

Before production data: retention/erasure/legal hold/backup expiry approved; provider data handling reviewed; backup restore drill and incident rehearsal completed; load/abuse limits and alerts validated; independent staging penetration test completed; critical/high findings resolved. No owner-acceptance exception is permitted for production-data release.

Never claim attack-proof or zero vulnerabilities.

## Per-PR security review

- [ ] Authenticated identity is server-derived.
- [ ] Active membership and tenant scope are enforced.
- [ ] Role/resource authorization is explicit.
- [ ] Queries are parameterized and tenant-scoped.
- [ ] Sensitive data is not logged or returned unnecessarily.
- [ ] State changes are transactional and idempotent where needed.
- [ ] Concurrency/races are addressed.
- [ ] Sensitive actions are audited.
- [ ] Errors do not disclose internals.
- [ ] Negative and cross-tenant tests exist.
- [ ] Migrations and indexes are reviewed.
- [ ] Dependency changes and CI results are reviewed.
