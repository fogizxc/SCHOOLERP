# Cross-Panel Workflow Ownership

| Workflow | Initiator / operator | Approval or authority | System responsibility |
|---|---|---|---|
| New school onboarding | Software Owner | Software Owner | Create one independent school tenant; issue School Owner and Account Manager activation invitations |
| Admission lifecycle | Admission Officer | School-defined admission authority | Track enquiry/application/documents/assessment/selection/confirmation |
| Admission handover | Admission Officer submits | Account Manager accepts | Create student record, generate admission number, create or link guardian identity |
| Student/parent credentials | Account Manager | Approved role templates only | Secure expiring invitations, idempotent bulk sends, delivery states |
| Class teacher assignment | Principal | Principal | One primary class teacher per section/session; preserve history |
| Biometric attendance | Device adapter | School policy and authorized correction roles | Map device person IDs to school identities, ingest/deduplicate raw events, compute attendance |
| Staff onboarding | HR Manager | School Owner/authorized governance | Create employee record and trigger the agreed staff credential path |
| Exam timetable | Principal | Principal publishes | Constraint-based draft, conflict report, versioned publication |
| Room and seating plan | Principal | Principal publishes | Enforce two-to-six classes per sitting, room capacity, unique seats, stable shuffled allocation |
| Fee clearance | Accountant/Finance Engine | Finance policy | Calculate authoritative applicable balance and clearance state |
| Hall ticket | Principal exam workflow | No fee-gate bypass | Generate/download only when ledger confirms clearance; embed published room and seat |
| Marks and results | Teacher enters marks | Principal finalizes | Validate, calculate results, freeze/version, generate ZIP/PDF package |
| Promotion | System after result finalization | Principal only for RE decisions | Automatically promote passed eligible students; idempotently queue RE cases |
| RE decision | Principal | Principal | Manually promote or retain with reason and audit |
| Transfer Certificate | Principal | Principal issues | Immediately remove from active roster/future promotion; retain history; no mandatory countersign |
| Payroll | HR Manager prepares | School approval workflow | Validate payroll batch and hand off approved batch |
| Payroll disbursement | Accountant | Financial approvals | Process payments, ledger entries, and reconciliation |
| Library fine | Librarian records | Finance rules | Create a finance-linked charge; never maintain a shadow ledger |
| Platform commission | Software Owner sets policy | Platform governance | Calculate 1% only over approved eligible transaction scope, with reversals and audit |

## Required invariants across workflows

- Every transition is authorized on the server.
- Every transition has a valid source state and target state.
- Duplicate/replayed requests do not duplicate financial, identity, message, promotion, or seating records.
- Important transitions are transactionally consistent and auditable.
- Background jobs re-check current eligibility and tenant context before acting.
- User-facing success is shown only after the authoritative operation commits.
