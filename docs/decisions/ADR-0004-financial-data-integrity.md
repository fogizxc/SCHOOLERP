# ADR-0004: Financial Data Integrity and Currency Representation

- Status: Accepted technical invariants; accounting policy details remain open.
- Date: 2026-12-29.

## Decision

- Never use IEEE-754 floating point (number arithmetic) for money.
- Use integer minor units (e.g. paise for INR) with an ISO 4217 currency code and documented currency exponent. Use bigint-safe handling in TypeScript/JSON or a decimal library where a value exceeds safe integer range.
- If exact fractional rates or intermediate percentage calculations are needed, use exact decimal arithmetic and define rounding at the posting boundary. Do not round repeatedly during intermediate calculations.
- Every posted journal/ledger transaction balances.
- Posted financial history is not overwritten or hard-deleted; corrections are reversals and adjustment entries.
- Every financial write is transactional and carries actor, tenant, idempotency reference and audit/correlation ID.
- Payment and provider webhook processing is signature-verified, replay-resistant and idempotent.
- Provider event IDs and idempotency keys have database uniqueness constraints.
- A pending/initiated payment is not considered settled or fee-cleared.
- A fee waiver, concession or scholarship affects fee clearance only after approval and posting to the authoritative ledger.
- Hall-ticket generation and download re-check the current authoritative fee-clearance service and have no bypass.
- Library fines are finance-linked charges, never a separate shadow ledger.
- HR prepares payroll; Accountant performs the authorized financial disbursement/reconciliation workflow.

## Commission

The approved default rate is 1% of eligible transactions. The eligible transaction categories, collection methods, adjustments and exact commission base are unresolved in PD-001. Therefore:
- Build ledger/settlement capabilities so commission entries can reference source transactions and reversals.
- Keep the rate and eligibility policy versioned/configurable.
- Do not calculate or invoice commission until PD-001 is resolved.
- Do not assume online-only collections, ignore cash/cheque, add SaaS licensing charges or hardcode taxes.

## Production block conditions

Production finance cannot launch until the school accounting policies, tax applicability, invoice/receipt numbering, reconciliation rules, applicable fee heads and commission scope are signed off by the product owner and reviewed by a qualified accounting/tax professional.
