# ADR-0002: Authentication Provider and Session Management

- Status: Accepted baseline, subject to the integration/security spike in Block 1.
- Date: 2026-12-29.

## Context

The ERP needs account activation, secure login, server-side sessions, session revocation, password reset, MFA, and PostgreSQL persistence. Authentication cryptography must not be hand-rolled. The identity provider must integrate with Fastify, PostgreSQL and the school-membership authorization model.

## Decision

Use Better Auth 1.7.32 with its PostgreSQL-backed Drizzle adapter as the initial self-hosted authentication foundation. Keep authentication tables in a dedicated PostgreSQL schema (for example auth) separate from tenant-owned school business tables.

Use standard database-backed cookie sessions. Do not enable stateless JWT-only sessions for the browser portal. Configure:
- HTTPS-only Secure, HttpOnly cookies in production.
- Appropriate SameSite settings for the deployed origin model.
- Exact trusted-origin allowlist; no wildcard production origins.
- Staff sessions: 30-minute idle timeout and 12-hour absolute lifetime.
- Platform administrator sessions: 15-minute idle timeout and 8-hour absolute lifetime.
- Session expiry, refresh/update policy and revocation must be tested against both idle and absolute limits; refresh must never extend the absolute lifetime.
- CSRF/origin protection for cookie-authenticated state-changing operations.
- MFA for Software Owner and privileged school administrators.
- Single-use, expiring invitation activation tokens.
- Email verification/activation where required by onboarding.

**Password hashing requirement (approved): Argon2id.** The earlier scrypt-default wording is superseded. Configure Better Auth through its documented password-hash extension point to use a maintained Argon2id implementation (the documented API exposes custom password hash and verify callbacks; see https://better-auth.com/docs/authentication/email-password). The upstream example starts at 64 MiB memory, 3 iterations, 4 lanes and 32-byte output; treat these as starting parameters and verify current OWASP guidance, runtime memory budget, login latency and concurrency before production. Do not implement Argon2, password derivation, salts, or verification yourself. Before merging auth implementation, prove the exact Better Auth 1.7.32 extension API, parameter configuration, native/runtime compatibility, constant-time verification behavior, and migration/rehash behavior with integration tests. If the pinned release cannot safely support Argon2id through a maintained interface, stop and present a replacement ADR for explicit owner approval; do not silently fall back to scrypt or another algorithm.

Better Auth 1.7.32 is the starting stable 1.7 pin, with the matching Drizzle adapter at exactly 1.7.32. Recheck the latest stable patch and advisories immediately before lockfile creation. If Email OTP sign-in is enabled, follow the 1.7.32 migration guidance (`signIn.emailOtp` replaces the Email OTP `verifyEmail` flow) and prove it with an integration test. Do not silently change the authentication flow.

## Cookie and session invariants

- Production cookie name must use the __Host- prefix, with Secure, HttpOnly, Path=/, and no Domain attribute; configure SameSite deliberately for the actual origin/deployment model.
- Enforce idle and absolute lifetimes independently. The server must use a server-maintained last-activity timestamp for idle expiry and the immutable session creation time for absolute expiry. A session refresh/activity update may move last activity but must never extend the absolute deadline.
- Determine whether a session belongs to a platform administrator or a school staff member from server-side identity/membership/privilege records, never a client field. Apply the correct policy before authorizing a request.
- If Better Auth's native session expiry/update settings cannot express both independent limits, enforce the missing limit in a tested server-side session validation layer or supported lifecycle hook. Do not rely on client clocks or client activity timestamps.
- Throttle last-activity writes to avoid updating the session row on every request, but prove the throttle cannot extend idle expiry beyond the approved limit. Revoke expired sessions and deny them before domain access.
- Session secrets/tokens must be generated and validated by Better Auth; never log raw cookies, tokens, password hashes, reset tokens, or invitation secrets.
- Session records are server-side and revocable. A client-supplied role or school ID is never authoritative.
- MFA is mandatory for Software Owner and privileged school administrators before production access; recovery codes and recovery procedures must be one-time/securely stored and tested.

## Database and migration ownership

- Use the Better Auth Drizzle adapter for the auth schema.
- Use Drizzle migrations as the schema source of truth.
- Generate Better Auth schema from the pinned auth configuration and review the generated schema before committing it.
- Keep auth identity/session records global and separate from school-owned student, employee and guardian person records.
- Never embed school roles in the auth session as the sole source of authorization. The session authenticates a user; the application resolves active school membership and permissions server-side.

## Tenant boundary integration

For every school-scoped request:
1. Validate the Better Auth session.
2. Resolve the authenticated user ID.
3. Start a PostgreSQL transaction.
4. Set transaction-local app.user_id from the validated session.
5. Resolve the caller's active school membership under a policy that permits the user to see only their own memberships.
6. Validate the assigned role template and any required delegation.
7. Set transaction-local app.school_id from that validated membership.
8. Perform all tenant-owned queries and writes inside that transaction.
9. Commit/rollback; transaction-local settings disappear with the transaction.

Do not accept a school ID header/body field as the tenant context. A client may select among already-authorized memberships, but the server must verify the membership before establishing the school context.

## Security spike and acceptance

Before adopting the provider in a production login flow:
- Run a clean install with Node 26 LTS and the chosen TypeScript version.
- Test Better Auth's Fastify integration with the exact pinned release.
- Test PostgreSQL 18.7 plus Drizzle adapter migration/transaction behavior.
- Verify session revoke, expiry, cookie flags, trusted origin and CSRF behavior.
- Verify account activation tokens are single-use, expiring and safely stored.
- Verify password reset does not allow account enumeration and revokes sessions as required.
- Verify no auth/session response includes cross-school membership details the user is not authorized to see.
- Add integration tests; do not accept documentation-only claims.

If any compatibility/security test fails, stop and record a replacement provider ADR rather than patching around the failure with custom auth code.

## Upstream implementation reference

- Better Auth Email & Password: https://better-auth.com/docs/authentication/email-password — documents the custom password hash/verify callback API and an Argon2id example.
- Better Auth Security: https://better-auth.com/docs/reference/security — confirms scrypt is the default and password hashing can be customized.

Pin the implementation to the installed Better Auth 1.7.32 API and verify its TypeScript types. Documentation from a moving latest branch is supporting reference only; the installed package and lockfile are authoritative during implementation.

## Upstream implementation reference

- Better Auth Email & Password: https://better-auth.com/docs/authentication/email-password — documents the custom password hash/verify callback API and an Argon2id example.
- Better Auth Security: https://better-auth.com/docs/reference/security — confirms scrypt is the default and password hashing can be customized.

Pin the implementation to the installed Better Auth 1.7.32 API and verify its TypeScript types. Documentation from a moving latest branch is supporting reference only; the installed package and lockfile are authoritative during implementation.

## Consequences

Positive:
- Maintained auth/session behavior and provider integrations.
- Fastify and PostgreSQL integration is documented upstream.
- User identity and school memberships remain separate.
- Less custom security-sensitive code.

Trade-offs:
- Better Auth schema and upgrade behavior must be reviewed.
- Auth provider upgrade cadence becomes a security maintenance obligation.
- School membership/role authorization remains application-owned and must be tested independently.
