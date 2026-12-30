# Feature Readiness and Decision Gates

This file converts the open-decision register into an execution contract. It does not invent answers or treat prototype UI as product approval.

## Rules for Opus

1. A feature is buildable only when its required invariants and policy inputs are approved.
2. An open decision blocks only the affected feature; unrelated safe foundation work may continue.
3. Build reusable, policy-neutral data structures only when they do not prejudge the open decision. Do not expose unfinished behavior as production-ready.
4. Every decision must be recorded in docs/decisions/open-decisions.md and, when architectural, an ADR. Update the relevant acceptance tests and this gate table in the same PR.
5. Never infer legal, tax, privacy, statutory, financial or identity rules from sample data, Stitch screens, competitor products or model knowledge.
6. If a decision is not supplied, use an explicit disabled/unavailable state and return a stable domain error; never silently choose a default.

## Feature gates

| Feature | Gate | Safe work allowed before decision |
|---|---|---|
| Commission calculation and payout | PD-001 transaction eligibility, reversals, fees and tax treatment approved | Record ledger events and preserve immutable source data; no commission amount/payout |
| Staff account activation | PD-003 provisioning authority approved | Employee records and non-login HR workflow; no invitation or role grant |
| Results and promotion | PD-004 academic rules approved | Configurable policy schema and draft UI; no production pass/fail/promotion decisions |
| Hall-ticket eligibility | PD-005 applicable fee heads/cutoff policy approved | Build ledger-backed eligibility engine interface and deny-by-default state; no ticket until policy configured |
| Biometric ingestion | PD-006 actual supported hardware/protocol selected | Device-neutral adapter interface, synthetic event tests; no claim of live compatibility |
| Email/WhatsApp delivery | PD-007 provider, templates, callbacks and secrets model approved | Notification outbox and provider-neutral status model; no live dispatch |
| Accounting/payroll compliance | PD-008 accounting/tax/statutory treatment reviewed | Exact ledger primitives and configurable chart structures; no statutory compliance claim |
| Admission number generation | PD-009 display format approved | Enforce school-lifetime uniqueness/non-reuse and reserve IDs; no user-facing format decision |
| Section allocation | PD-010 capacity, waitlist and override authority approved | Read-only capacity reporting; no automatic allocation or override |
| Retention/erasure | PD-011 retention, legal hold, backup expiry and deletion rules approved | Data inventory, classification, access minimization and synthetic tests; no irreversible production deletion |

## Authentication is not an open product decision

Argon2id, database-backed server-side sessions, staff 30m idle/12h absolute lifetime, platform-admin 15m idle/8h absolute lifetime, __Host- cookie requirements and MFA for privileged administrators are approved technical invariants in ADR-0002. They must not be weakened without explicit owner approval and a replacement ADR.

## Required evidence before production

- Every open decision affecting shipped behavior is resolved and linked to approval evidence.
- No disabled feature is presented as operational or silently uses a default.
- Security and privacy controls are tested against real application code and production-like infrastructure.
- Legal/accounting/tax policy has qualified review where required.
- Retention, backup deletion, restore and incident-response procedures have been exercised.
