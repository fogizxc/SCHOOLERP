# Tenancy, Data Protection, and Data Lifecycle

## Tenant ownership

- One independent school equals one tenant and one campus.
- Tenant-owned records must have an explicit school boundary or an enforced relation to one.
- Platform records are separate and must not accidentally become school-visible.
- Do not model school branches or branch IDs.
- A school may have many classes, sections, rooms, departments, buildings, and devices; these remain within the same school tenant.

## Database isolation

- Apply PostgreSQL RLS to all school-scoped data.
- Enforce foreign-key relationships that prevent linking records across schools.
- Use restrictive runtime database roles; migrations use a separate privileged identity.
- Tenant context is set transaction-locally only after membership validation.
- Background jobs establish the same tenant context explicitly.
- Unscoped operations require a narrowly defined platform capability and audit record.

## Personal data classification

Treat these as sensitive:
- Student identity, date of birth, guardian/contact data, photographs, addresses, and documents.
- Parent/guardian identity, contact information, relationships, and consent.
- Employee identity, documents, employment records, attendance, leave, salary, and HR case records.
- Payment details, fee ledgers, bank references, receipts, invoices, refunds, and payroll.
- Examination marks, results, discipline records, and student support information.
- Device IDs, attendance events, and any biometric-related identifiers.
- Uploaded files and generated report archives.

Collect only the fields required for the stated school purpose. Do not put sensitive personal data in logs, URLs, analytics events, or error messages.

## Biometric data

- Prefer biometric matching on the device.
- Central system should store a device identifier mapping and attendance event metadata, not raw fingerprint/face templates, unless a device's verified integration requires storage and a separate privacy/security approval is documented.
- Encrypt device credentials and rotate/revoke them.
- Provide a non-biometric alternative where necessary.
- Document vendor retention and deletion behavior.

## Files and generated reports

- Store documents and result ZIPs in private object storage.
- Use random object keys unrelated to admission numbers or personal identifiers.
- Authorize every download with a short-lived URL or server-mediated stream.
- Keep tenant ownership metadata and test cross-tenant object access.
- Scan/validate uploads where feasible.
- Generated result ZIPs are versioned, private, and invalidated/replaced after an authorized result correction.
- Do not expose public permanent URLs for student records.

## Retention and deletion

- Do not hard-delete student academic, attendance, finance, result, or TC history as a normal lifecycle operation.
- TC, withdrawal, archive, and employee exit are status/lifecycle transitions with historical record retention.
- Define retention periods, legal holds, guardian consent and deletion handling before production.
- Data erasure requests must be reconciled with statutory retention obligations and financial/audit record requirements.
- Backups must have documented retention and secure deletion/expiry.

## Audit history

Critical records need an audit trail that captures actor, school, timestamp, action, object identifier, old/new relevant state or safe diff, reason, and correlation ID.
Do not store full secrets or unnecessary PII in audit payloads.
