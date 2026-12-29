# Open Product and Technical Decisions

Do not silently make these decisions. Resolve them through a product decision or a documented ADR before the affected feature becomes production behavior.

## Product decisions

### PD-001 — Eligible transactions for 1% platform revenue share
Status: Open; implementation of commission calculation is blocked.

Confirm whether eligible transactions include:
- Online tuition/fee payments.
- UPI, card, net banking.
- Cash and cheque recorded by the Accountant.
- Admission and registration payments.
- Examination/activity/library charges.
- Partial and advance payments.
- Discounts, scholarships, waivers, refunds, reversals, chargebacks.
- Gateway fees and taxes.

The approved rate is 1%, but the eligible transaction base is not yet complete. Do not assume online-only or add a separate SaaS license fee. Tax treatment must be configurable and separately reviewed.

### PD-002 — Multiple guardians and family account behavior
Status: Working rule recommended; confirm before final identity schema.

Recommended model: one account per real parent/guardian identity, each identity can link to multiple students; a student can have multiple authorized guardians with relationship, primary-contact, consent, and access flags. Do not force one login per family if two distinct guardians need separate accounts.

### PD-003 — Credentials for staff roles other than Principal and Vice Principal
Status: Open.

Confirmed: Software Owner initially provisions School Owner and Account Manager. Account Manager provisions student/parent and Principal/Vice Principal accounts. Define who provisions teacher, accountant, librarian, admission officer, and HR Manager accounts (likely through School Owner/HR-approved employee onboarding) before implementing staff activation.

### PD-004 — School academic policy defaults
Status: Configurable per school; defaults not yet specified.

Define default pass criteria, grace-mark policy, promotion rules for each grade/class, subject exemption, supplementary exam, repeat/retain rules, school timezone, attendance thresholds, and term/session rollover policy. Do not hardcode values.

### PD-005 — Fee-clearance scope
Status: Partially open.

Hard invariant: no ticket when applicable dues are outstanding. Define which fee heads/installments are considered applicable for a particular exam and cutoff date. The resulting eligibility calculation must be auditable and must never allow a role-based bypass.

### PD-006 — Biometric hardware vendors
Status: Open until model selection.

Select actual device models and supported SDK/API/protocol. Do not promise support for arbitrary devices. Define device-side matching, offline event format, enrollment, clock synchronization, credential rotation, and non-biometric fallback.

### PD-007 — WhatsApp and email providers
Status: Open.

Choose provider(s), template approval flow, sender ownership, language policy, delivery callback verification, rate limits, and retention. School BYOK secrets must be encrypted and never exposed after save.

### PD-008 — Accounting and tax policy
Status: Open.

Confirm chart of accounts, accounting basis, invoice/receipt numbering, GST/tax applicability, statutory payroll filings, and accounting period policy with qualified accounting/tax review. Do not hardcode an assumed tax percentage based only on prototype content.

### PD-009 — Admission number format and uniqueness scope
Status: Open.

Define format and whether uniqueness is school-lifetime or session-scoped. The number must never be reused after cancellation/TC.

### PD-010 — Class capacity and student allocation policy
Status: Open.

Define whether students can be assigned across sections automatically, whether the Principal must approve capacity overrides, and how waitlisted students are treated.

## Technical ADRs to create

- ADR-0001: selected web/API/database stack and modular monolith boundary.
- ADR-0002: authentication library/provider and session/MFA design.
- ADR-0003: PostgreSQL RLS and tenant-context transaction implementation.
- ADR-0004: money representation, ledger model, and idempotency.
- ADR-0005: background job mechanism and object storage.
- ADR-0006: screen import, route manifest, and shared UI architecture.
- ADR-0007: biometric integration adapter contract after hardware selection.

An ADR must state context, options, decision, trade-offs, verification plan, and status.
