# Architecture Baseline

Status: proposed implementation baseline for Opus to validate with a small technical spike before broad feature work. Record any material change in an ADR. Prefer the simplest design that meets the requirements.

## Architectural shape

Use a **modular monolith** with an API-first backend and one web application. Keep modules separated by domain boundaries inside one deployable backend. Do not split into microservices unless load, isolation, independent deployment, or team ownership demonstrates a real need.

Suggested initial workspace:

~~~text
apps/
  web/                  # React + TypeScript web portals
  api/                  # Fastify + TypeScript modular API
packages/
  contracts/            # Shared request/response schemas and API types
  ui/                   # Shared UI primitives only when genuinely reused
  config/               # Shared lint/tsconfig only if needed
db/
  migrations/
  seeds/
docs/
design-reference/
~~~

Avoid empty packages created “for later”. Create packages only when there is actual shared code.

## Selected technology baseline (2026-12-29)

The first implementation should use these supported stable releases, with exact dependency versions and a committed pnpm lockfile. Recheck advisories immediately before installation; never silently upgrade to an alpha/beta/RC for production.

| Component | Baseline | Rationale |
|---|---|---|
| Node.js | 26.13.0 Active LTS | Current Active LTS line, with support scheduled through April 2029 |
| Package manager | pnpm 12.31.0 | Stable pnpm 12 line; pin explicitly rather than relying on the npm latest tag |
| Language | TypeScript 7.1.2 | Current stable compiler; strict mode |
| Web | React 19.3 + React DOM 19.3 | Current stable React line |
| Build | Vite 8.4.6 | Current Vite 8.4 maintenance release |
| CSS | Tailwind CSS 4.3.5 | Pin the stable 4.3 line; recheck current patch at lockfile creation |
| API | Fastify 5.12.10 | Minimum starting release; includes the December 2026 HTTP/2 stream-reset resource-exhaustion fix |
| Authentication | Better Auth 1.7.32 | Current stable 1.7 patch checked 2026-12-29; see ADR-0002 |
| Database | PostgreSQL 18.7 | Mature supported line; intentionally choose it over the newly released 19.0 initial release |
| ORM | Drizzle ORM 0.45.4 | Latest stable 0.45 line; do not use the 1.0 release-candidate line for the first production foundation |
| Auth adapter | @better-auth/drizzle-adapter 1.7.32 | Must match Better Auth version exactly |
| Validation | TypeBox + Fastify Type Provider | One validation schema source for request contracts and OpenAPI |
| Unit/integration tests | Vitest 5.1.2 + real PostgreSQL | Use actual PostgreSQL for RLS; mocks cannot prove RLS |
| Browser E2E | Playwright 1.66.1 | Stable release checked 2026-12-29; synthetic school fixtures only |
| Files | Private S3-compatible object storage | Local compatible storage for development/testing |

These are baseline versions, not a substitute for the generated lockfile. Opus must run a clean install, check peer dependencies and native module compatibility on Node 26, run tests, and commit the lockfile before declaring the toolchain established.

### Security pinning notes

- Fastify 5.12.10 is the minimum starting pin: it includes the December 2026 fix for HTTP/2 stream-reset resource exhaustion (CVE-2026-154395 / GHSA-7qrp-hgc9-5878), in addition to earlier 5.12.9 security fixes. Do not pin 5.12.9 or below.
- Better Auth and its Drizzle adapter must both be 1.7.32. If Email OTP sign-in is enabled, follow the 1.7.32 migration guidance (`signIn.emailOtp` rather than the deprecated Email OTP `verifyEmail` flow); add an integration test for the chosen verification/login flow. Re-run dependency/advisory checks before installation.
- Use PostgreSQL 18.7 for the initial product foundation. Evaluate PostgreSQL 19 only after the chosen Node/Drizzle/auth driver versions have an explicit compatibility matrix and staging test.
- Use stable Drizzle 0.45.4; do not introduce the Drizzle 1.0 RC migration/relations changes in the first foundation.
- Pin GitHub Actions to full commit SHAs and enable Dependabot updates. Keep action updates reviewed and tested.

## Authentication

Do not hand-roll password hashing, session-token cryptography, MFA cryptography, or recovery-token design.

Use Better Auth 1.7.32 and its matching Drizzle PostgreSQL adapter as documented in ADR-0002. Validate:
- Fastify integration with the exact pinned version.
- PostgreSQL/Drizzle transaction and migration behavior.
- Database-backed session revoke/expiry.
- MFA/passkey behavior and recovery policy.
- Invitation/activation flows.
- Cookie flags, CSRF/origin protections and trusted-origin allowlist.
- Separation of user identity from school membership and permissions.
- Current security advisories, maintenance status and license.

Use Argon2id as the approved password-hashing requirement through Better Auth's documented, maintained custom-hash integration and a maintained Argon2 implementation. Never hand-roll cryptography. Prove exact pinned-library support, parameters, verification and migration/rehash behavior before enabling login. If support cannot be demonstrated, stop for owner approval of a replacement ADR; never silently use the default scrypt implementation. Apply the approved staff and platform-administrator idle/absolute session limits and __Host- cookie rules in ADR-0002.

## Tenant isolation

- One independent school is one tenant boundary, represented by a stable school_id.
- Platform-level records are separate from school-scoped records.
- All tenant-owned tables carry an explicit tenant key or are reachable only through a tenant-owned parent with enforced constraints.
- PostgreSQL Row-Level Security is defense in depth, not a replacement for application authorization.
- Use a restricted application DB role that is not superuser and has no BYPASSRLS.
- Set tenant context only after authenticating the caller and validating active school membership.
- Set context transaction-locally (for example, SET LOCAL within the same transaction). Never trust a tenant ID header or query parameter from the client.
- Ensure all queries for tenant data execute under the validated tenant transaction.
- Background jobs must carry a validated tenant ID and establish tenant context in their own transaction.
- Migrations use a separate privileged role; normal API runtime must not.
- RLS defaults should deny access when tenant context is absent.
- Test cross-tenant reads, writes, deletes, joins, exports, and background jobs using real PostgreSQL and separate DB connections.

## Domain module boundaries

Start with these modules, but create them as code is implemented:
- Identity and access.
- Schools/tenancy.
- Admissions.
- Student information and guardians.
- Staff/HR.
- Academic structure and timetable.
- Attendance and device adapters.
- Examinations, hall tickets, seating, marks, and results.
- Promotion and TC lifecycle.
- Finance and accounting.
- Payroll integration.
- Library.
- Communication and invitations.
- Documents/object storage.
- Notifications and audit.
- Platform revenue share.

Do not create one service or database per module.

## Data and transaction rules

- Use database constraints for uniqueness, foreign keys, valid state transitions, and idempotency.
- Use transactions for multi-record domain operations.
- For money, never use JavaScript floating-point arithmetic. Use integer minor units (paise) or exact decimal types end-to-end; choose one representation and document rounding.
- Financial history is append-only where needed. Corrections use reversals/adjustments rather than destructive edits.
- Payment webhooks and bulk jobs must be idempotent.
- Use an outbox/transactional job pattern only where needed to prevent lost side effects; do not introduce a generic event bus.
- Store timestamps in UTC and apply the school's configured timezone for display and policy calculation.
- Use optimistic concurrency or unique constraints for race-prone workflows.

## Deployment posture

Keep deployment technology simple and portable. Containerize web/API and run PostgreSQL as a managed or properly operated database service. Separate dev, staging, and production. Do not hardcode secrets or provider-specific assumptions into domain logic.

## Deferred until justified

Do not add by default:
- Microservices.
- Kubernetes.
- Redis.
- GraphQL.
- Event sourcing.
- CQRS.
- Generic repository/DAO abstraction layers.
- A custom plugin architecture.
- A second database.
- A workflow engine framework.
- A full analytics warehouse.
- Mobile application implementation before the web/API vertical slices are stable.

A deferred item can be revisited only with measured evidence and a short ADR explaining the trade-off.
