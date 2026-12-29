# ADR-0003: PostgreSQL Row-Level Security and Tenant Context

- Status: Accepted security design baseline; implementation must prove it with real PostgreSQL tests.
- Date: 2026-12-29.

## Context

One school is one independent tenant. The platform uses one PostgreSQL database. A compromised or incorrectly scoped query must not expose or mutate another school's records.

## Decision

Use PostgreSQL Row-Level Security (RLS) as defense in depth, combined with server-side authorization and explicit tenant-aware foreign keys.

### Roles

Create separate database roles:
- Migration/owner role: schema and migration operations only; not used by the API.
- Runtime API role: non-superuser, no BYPASSRLS, no ownership of tenant tables, minimum required table/function grants.
- Optional read-only reporting role only if a real use case justifies it.

Tenant tables should use FORCE ROW LEVEL SECURITY where appropriate so table owners do not accidentally bypass policies during normal application use.

### Important limitation of GUC-based tenant context

Custom PostgreSQL settings such as `app.user_id` and `app.school_id` are user-settable by a session using the shared runtime role. Therefore, RLS policies that trust these settings are defense-in-depth against accidental unscoped queries; they are **not by themselves a security boundary against arbitrary SQL execution or SQL injection**. A caller able to execute arbitrary SQL as the runtime role may be able to set a different tenant context.

Required complementary controls:
- Parameterize every query; never concatenate request-controlled SQL fragments, identifiers, filters or sort expressions.
- Keep dynamic SQL behind strict allowlists and typed query builders.
- Never expose raw SQL or generic query endpoints to API inputs.
- Keep runtime grants minimal and prevent access to migration/owner credentials.
- Test SQL injection and mass-assignment independently of RLS tests.
- Treat a compromise of the API runtime role as a high-severity incident; RLS is not a substitute for query-layer security.

### Transaction context

Set two custom settings transaction-locally:
- app.user_id: authenticated identity ID from validated server session.
- app.school_id: school ID resolved from an active membership and role assignment.

Use parameterized SQL or Drizzle transaction APIs to set these settings. Use transaction-local set_config(..., true) or SET LOCAL; never use connection-global tenant settings.

### Membership bootstrap

Membership lookup occurs after authentication but before school context is known:
- Membership rows are protected by an RLS policy scoped to app.user_id.
- The authenticated user can see only their own membership rows.
- The requested/selected school is accepted only if an active membership exists.
- Once verified, set app.school_id for the rest of the transaction.
- School-owned records require both the correct app.school_id and relevant resource/action authorization.

### Policies

- Tenant-owned reads/writes default-deny when school context is absent.
- Every tenant table gets SELECT/INSERT/UPDATE/DELETE policies appropriate to its lifecycle.
- Apply WITH CHECK to writes so rows cannot be moved to another school.
- Use composite tenant-aware foreign keys for relationships between tenant-owned tables where useful.
- Global auth identity/session tables remain in the separate auth schema; they are not exposed to tenant clients directly.
- Platform-wide records require explicit platform authorization and their own narrowly scoped data-access policy.

### Application access

- A request-scoped Unit of Work/transaction establishes user and school settings.
- All tenant-scoped domain access must receive the active transaction object. Avoid helpers that silently open an unscoped DB connection.
- Background jobs include a validated school reference and establish fresh user/job and school context within each job transaction.
- Do not trust a client-supplied tenant header or route ID as proof of membership.

## Required proof tests

Run against real PostgreSQL, using the non-owner runtime database role:
- no user/school settings → zero tenant rows;
- School A user cannot SELECT School B rows even with the UUID;
- School A cannot UPDATE/DELETE School B rows;
- cross-school INSERT and foreign-key links are rejected;
- a forged school ID header/body/query cannot alter the context;
- a user can resolve only their own membership rows;
- revoked membership cannot establish school context;
- a pooled connection has no tenant settings after commit/rollback;
- parallel School A/School B requests cannot contaminate each other;
- joins, counts, search, exports and background jobs remain scoped;
- runtime role lacks superuser/BYPASSRLS/table-owner bypass capabilities.

Test migration setup and RLS under actual PostgreSQL 18.7. SQLite and mocked query tests are not valid substitutes for these isolation proofs.

## Consequences

This adds explicit tenant context to each tenant-owned transaction. That cost is accepted because it makes tenant scoping auditable and testable. Do not add schema-per-tenant or database-per-school complexity.
