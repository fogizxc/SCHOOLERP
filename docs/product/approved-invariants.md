# VidyaLedger — Approved Product Invariants

Status: consolidated from product decisions and the Stitch export review. This document is the implementation source of truth for confirmed rules. Unresolved items are listed separately in docs/decisions/open-decisions.md.

## Product shape

VidyaLedger is a multi-tenant SaaS School ERP for independent schools. One backend and data platform serve the web frontend and future mobile clients.

Exactly these 12 panels exist:

1. Software Owner — platform-wide SaaS administration.
2. School Owner — ownership, school configuration, governance, and approvals.
3. Principal — academic and operational leadership.
4. Vice Principal — delegated academic and operational coordination.
5. Account Manager — student/parent/Principal/Vice Principal account provisioning and admission handover acceptance.
6. Accountant — fees, payments, accounting, expenses, payroll financial processing, and commission reconciliation.
7. Teacher — teaching, assignments, attendance views, marks, and parent communication.
8. Student — personal academic and school portal.
9. Parent — linked-child family portal.
10. Librarian — library catalogue, circulation, inventory, fines, and digital library.
11. Admission Officer — enquiry-to-confirmed-admission workflow.
12. HR Manager — employee records, recruitment, attendance administration, leave, payroll preparation, and exit.

Do not add new panels. Shared backend modules are not panels.

## School and tenant model

- Each school is one independent tenant.
- Each school has exactly one campus.
- There are no branches, branch hierarchies, branch selectors, or branch-level access controls.
- Classes, sections, rooms, buildings, and departments are normal internal school structures, not branches.
- A school can connect any number of compatible biometric devices.
- No transportation module or transport operations are in scope.

## Identity and provisioning

- Software Owner initially provisions only the School Owner and Account Manager accounts for a new school.
- These initial invitations are sent through the platform-managed email service.
- Account Manager handles approved student and parent account provisioning and creates the designated Principal and Vice Principal accounts.
- Admission Officer completes and confirms admission processing, then submits the approved admission request to Account Manager.
- Account Manager reviews the request and accepts it. Acceptance creates the operational student record, generates a unique school admission number, and creates or links the parent/guardian account.
- Do not require Account Manager to re-enter already submitted admission-form data.
- Parent/guardian identity must be deduplicated across multiple children. One parent/guardian account can link to multiple children. Multiple authorized guardians for a student/family must be supportable; the same person must not receive duplicate accounts.
- Credential delivery uses secure, unique, expiring activation links. Never send permanent passwords over email or WhatsApp.
- Account Manager can trigger one bulk “Send All Pending Credentials” operation. Student and parent invitations are separate, individually tracked identities/links. If an existing parent is linked to another child, do not send a duplicate parent invitation.
- Message status tracking should represent only provider-confirmed states; “read” is optional when supported by the provider. Retries must be idempotent.

## Academic structure and class teachers

- Principal assigns one primary class teacher to each class section for an academic session.
- Teachers can also be allocated subject teaching assignments according to workload and timetable constraints.
- Assignment history must be retained when class teachers change.

## Attendance and biometric devices

- One school-wide Attendance Engine handles students and every employee category, regardless of ERP panel.
- The same school may connect any number of compatible biometric machines.
- A device-local identifier maps to a school person identity; it must not be permanently coupled to a panel name or role.
- Device compatibility depends on actual hardware SDK/API/protocol. Never claim universal device support without adapter verification.
- Preserve source events and auditable corrections; handle duplicate punches idempotently.
- Apply school policies to events (shifts, lateness, early departure, half-day, leave, holidays); the device itself does not decide official attendance status.
- Prefer on-device biometric matching. Do not centralize raw fingerprint/face templates unless a selected device integration genuinely requires it and a separate security/privacy review approves it.
- Provide non-biometric fallback where operationally required.

## Examinations, hall tickets, and seating

- Principal owns examination setup and publication; Vice Principal and Teachers perform delegated operations.
- Timetable generation must be constraint-based, detect hard conflicts, and produce a draft for review before publication.
- Rooms have a name, usable capacity, and seat layout.
- Each room sitting requires at least two selected classes and supports up to four optional additional classes (two to six classes maximum).
- Selected classes must be in a compatible exam and time slot. Combined eligible candidate count cannot exceed usable room capacity.
- Seating shuffles candidates across selected classes and optimizes to reduce same-class horizontal/vertical adjacency where possible.
- A published plan is stable. Reopening a page must never reshuffle it. Authorized regeneration creates a new version and retains the previous plan in audit history.
- Every eligible candidate receives one room and seat assignment for the applicable sitting; no student is assigned twice.
- **Hall-ticket generation and download require confirmed clearance of all applicable dues. This is a non-configurable, non-bypassable invariant.**
- No Principal override, temporary hardship release, warning-only mode, or disabled fee gate.
- An approved concession, scholarship, or waiver can affect eligibility only after it is posted to the authoritative financial ledger.
- Payment initiated/pending is not payment cleared. Use confirmed settlement/payment state according to the payment integration.
- Hall tickets automatically reflect the published timetable, room, seat, and version. Changed seating creates updated affected ticket versions and notifications.

## Results, promotion, and Transfer Certificates

- Authorized subject teachers enter marks; moderation/verification and approval follow school permissions.
- Principal approves and finalizes the result set.
- Derived totals, percentages, and grades use configured grading rules and exact decimal/integer arithmetic.
- Passing, eligible students are automatically promoted after final examination results are approved and finalized. Normal passing students must not require a manual Principal “run promotion” click.
- A promotion job may be previewed/reconciled/retried if necessary, but must be idempotent and must not promote a student twice.
- Students not meeting promotion criteria appear in the Principal's RE list. Principal manually decides promotion or retention, records a reason, and the system preserves the full decision history.
- Students with an issued TC are excluded from active lists and promotion processing.
- Principal generates and issues Transfer Certificates. No mandatory School Owner countersign is approved. A School Owner view can be informational/auditing only.
- On TC issue, remove the student from active class/section rosters, active attendance workflows, and future promotion. Preserve prior academic, attendance, finance, and document history. Never reuse the admission number.
- Class Teacher bulk result export is ZIP-only. ZIP contains one combined, print-ready PDF with exactly one student result per page. Do not add a separate bulk PDF download action.
- Generate finalized result packages asynchronously, store them in private object storage, version them after authorized result changes, and serve repeat downloads from storage.

## Finance and platform revenue share

- Accountant is responsible for school financial operations; School Owner provides oversight/approvals.
- Financial actions must be auditable and transactionally consistent.
- Refunds, reversals, chargebacks, discounts, scholarships, and waivers must be recorded explicitly; do not overwrite original financial history.
- HR Manager prepares payroll data. Accountant handles authorized financial disbursement/reconciliation.
- Default platform revenue share is 1% of eligible transactions.
- The exact eligible transaction categories and treatment of cash/cheque/UPI/online gateway, refunds, reversals, chargebacks, discounts, and waivers are not yet fully specified. Do not silently assume online-only.
- No separate SaaS subscription/license fee or hardcoded tax rate is approved in this specification. Tax treatment must be configurable and reviewed by qualified accounting/tax advisers before production.

## Permissions and data boundaries

- Account Manager may select only approved role templates when provisioning; no arbitrary cross-panel privilege escalation.
- School Owner owns school-level permission governance.
- Software Owner owns platform-level role templates and platform administration.
- Students only access their own records.
- Parents/guardians only access students linked to them with an active authorization relationship.
- Teacher access is scoped to assigned classes, sections, subjects, and permitted student data.
- HR confidential data is restricted to authorized roles.
- Accountant receives only HR information needed for payroll processing, not confidential HR case files.
- Librarian fine/payment records flow through the central Finance Engine; do not create an untracked parallel ledger.
- Critical actions require authorization, confirmation where appropriate, and immutable/auditable history.
