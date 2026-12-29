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
Status: Resolved — approved invariant.

Use one account per real parent/guardian identity. The same guardian identity can be linked to multiple children; a child can have multiple distinct authorized guardians with relationship, primary-contact, consent, and access flags. Never merge two people or deduplicate solely because they share a phone number. Existing guardian accounts must be linked rather than duplicated. Student and guardian invitations remain distinct, secure, single-use and expiring.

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
Status: Partially resolved — uniqueness scope approved; display format open.

Admission numbers are unique for the entire lifetime of a school and are never reused after cancellation, withdrawal, transfer, or TC issuance. Decide only the display format, prefix, and sequence presentation before implementing the admission-number generator.

### PD-010 — Class capacity and student allocation policy
Status: Open.

Define whether students can be assigned across sections automatically, whether the Principal must approve capacity overrides, and how waitlisted students are treated.

### PD-011 — Data retention, archival, and deletion policy
Status: Open; production data lifecycle is blocked until approved.

Define retention, archival, legal-hold, erasure, minimization, and backup-expiry rules for student/guardian records, employee/HR records, biometric event data, uploaded documents, exports, audit/security logs, and invitation/session records. Do not invent statutory retention periods or promise deletion from immutable backups without a documented lifecycle design. This does not block the initial synthetic-data identity/RLS foundation.

## Existing technical ADRs

- ADR-0001: modular monolith baseline — proposed; confirm with implementation spike.
- ADR-0002: Better Auth provider/session baseline — accepted subject to integration/security spike.
- ADR-0003: PostgreSQL RLS and tenant-context baseline — accepted; proof tests mandatory.
- ADR-0004: financial integrity and money representation — accepted; product accounting/commission decisions remain open.
- ADR-0005: PostgreSQL-backed jobs and private object storage — accepted baseline.
- ADR-0006: frontend/reference integration — accepted baseline; route manifest generated from committed inventory and HTML pages during frontend integration.
- ADR-0007: biometric adapter contract — create only after device model/protocol selection.

An ADR must state context, options, decision, trade-offs, verification plan, and status.
