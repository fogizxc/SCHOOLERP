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

## Proposed technology baseline

Validate current stable versions and compatibility before pinning dependencies. Commit exact versions and a lockfile; do not blindly use floating versions.

- Language: TypeScript with strict type checking.
- Workspace/package manager: pnpm workspaces, kept minimal.
- Web: React + Vite + TypeScript; Tailwind CSS using the design tokens extracted from Stitch.
- UI primitives: native accessible controls first; add Radix/shadcn-style primitives selectively when they solve a real interaction/accessibility need. Do not install a large component framework just to recreate every screen.
- API: Fastify + TypeScript, REST endpoints, request validation, generated OpenAPI.
- Validation/contracts: one schema system shared across request validation and API contract generation (TypeBox or a proven equivalent selected during the spike). Avoid separate handwritten frontend/backend types.
- Database: PostgreSQL, relational schema, migration files committed to Git.
- Data access: Drizzle ORM for routine typed queries plus explicit SQL migrations/queries where PostgreSQL features (including RLS and constraints) need direct control.
- Background work: begin with PostgreSQL-backed jobs for email/WhatsApp delivery, report/ZIP generation, and other async tasks. Add Redis only if measured workload or a concrete feature requires it.
- File storage: private S3-compatible object storage; local development may use a compatible local object store.
- API documentation: OpenAPI generated from validated schemas.
- Tests: Vitest for unit/integration tests, real PostgreSQL for database and RLS tests, Playwright for browser E2E. Use Fastify's injection/testing support for API tests.
- Local environment: Docker Compose for PostgreSQL and any required local object storage. No Kubernetes in the initial architecture.

## Authentication decision gate

Do not hand-roll password hashing, session-token cryptography, MFA cryptography, or recovery-token design.

Before implementing authentication, compare a currently maintained TypeScript authentication library (for example Better Auth) with a small self-hosted OIDC option. Validate:
- Fastify integration.
- PostgreSQL adapter behavior.
- Server-side session revocation and expiry.
- MFA/passkey support.
- Invitation/activation flows.
- Session cookie security.
- Tenant membership integration.
- Maintenance status and license.

Choose one and record ADR-0002. Implement the product's school membership and permissions around the selected identity system; do not duplicate identity stores.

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
