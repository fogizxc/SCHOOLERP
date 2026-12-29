# Quality Gates and Test Strategy

## Test pyramid

### Unit tests
Test pure domain rules:
- Promotion eligibility.
- Fee-clearance calculation.
- Commission calculation once the scope is approved.
- Timetable and seating constraints.
- Admission-number generation.
- Parent/guardian deduplication.
- Invitation expiry/idempotency.
- Money rounding and ledger invariants.
- State transition validators.

### Integration tests
Run against real PostgreSQL:
- Migrations from empty database.
- RLS policies and tenant context.
- Unique constraints and concurrent operations.
- Transaction rollback.
- Payment/webhook idempotency.
- Invitation and activation persistence.
- Job execution under tenant context.
- Object-storage authorization metadata.

Do not substitute SQLite for PostgreSQL RLS tests.

### API tests
- Authentication and session lifecycle.
- Active school membership.
- Role/action permissions.
- Schema validation.
- Pagination/filtering safety.
- Rate limits.
- Error contracts.
- Idempotency.

### Browser E2E tests
Use synthetic seeded schools and Playwright:
- Sign in as each representative role.
- Navigate panel pages.
- Complete admission handover.
- Link multiple children to one parent/guardian.
- Record attendance events and review corrections.
- Assign class teacher.
- Create/publish exam timetable and seating.
- Confirm fee-cleared hall ticket succeeds and fee-pending hall ticket is blocked.
- Enter marks, finalize results, download ZIP, inspect PDF page count.
- Verify automatic promotion and RE path.
- Issue TC and verify active roster/promotion exclusion.
- Prepare payroll and process authorized disbursement.

### Security tests
See docs/security/security-and-verification.md. Security tests must include negative cases; a happy-path suite is insufficient.

## Test data

- Use at least two synthetic schools for tenant tests.
- Include users with multiple memberships only if the approved membership model allows it.
- Include parents/guardians linked to multiple students and multiple guardians linked to a student.
- Include payment pending/success/failure/refund/reversal scenarios.
- Include passing, RE, TC-issued, withdrawn, and archived students.
- Never use real student or employee information in tests.

## Commands and scripts

Once the toolchain is selected, expose consistent root commands:
- pnpm lint
- pnpm typecheck
- pnpm test
- pnpm test:integration
- pnpm test:e2e
- pnpm test:security
- pnpm db:migrate
- pnpm db:seed

Exact commands may change with the final toolchain, but document them in one place.

## CI requirements

Pull requests must run:
- Install from lockfile.
- Format/lint.
- Typecheck.
- Unit tests.
- Integration tests against PostgreSQL.
- Build.
- Secret scanning.
- SAST.
- Dependency audit.
- Migration validation.

E2E/DAST may run as separate CI jobs where environment/runtime needs differ, but must gate release.

## Definition of green

A code block is green only if all relevant required checks ran and passed. Report skipped checks explicitly. Never suppress or downgrade failing tests simply to make CI green.
