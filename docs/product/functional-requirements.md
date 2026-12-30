# VidyaLedger — Functional Requirements Specification

Status: implementation baseline consolidated from approved product decisions.  
Audience: Opus 5.6, backend/frontend engineers, QA and security reviewers.

This document defines the expected product behavior. The Stitch export is a visual reference. It does not supersede these requirements. Unresolved business decisions are tracked in \`docs/decisions/open-decisions.md\`; do not invent their answers.

## 1. Product scope

VidyaLedger is a multi-tenant School ERP delivered as one SaaS product. A single API and data platform support the web application and future mobile clients.

### 1.1 Exactly 12 panels

1. Software Owner
2. School Owner
3. Principal
4. Vice Principal
5. Account Manager
6. Accountant
7. Teacher
8. Student
9. Parent
10. Librarian
11. Admission Officer
12. HR Manager

Authentication and shared services are not extra panels. Do not create additional panel types.

### 1.2 School structure

- One school is one independent tenant.
- Every school has exactly one campus.
- No branches, sub-schools, branch selectors, branch-level records, or branch access control.
- Classes, sections, buildings, rooms, departments and biometric devices are structures inside that one school.
- There is no transportation module.

### 1.3 Product invariants

- Tenant isolation must be enforced by the server and PostgreSQL RLS.
- Users cannot choose or forge their tenant by changing request fields, query parameters or headers.
- Financial history must be auditable and transactionally consistent.
- Hall-ticket generation and download are blocked unless all applicable fees are confirmed cleared. There is no bypass.
- Finalized passing students are promoted automatically.
- RE cases are decided by the Principal.
- Principal-issued TC removes the student from active class lists and future promotion while preserving historical records.
- A parent identity can be linked to multiple children. Distinct authorized guardians can also be linked to one child.
- School-wide biometric attendance supports multiple compatible devices and all school people regardless of panel.
- Class Teacher result export is ZIP-only. The ZIP contains one combined PDF, one student result per page. Do not add a bulk-PDF download action.

## 2. Panel functional requirements

### 2.1 Software Owner

The Software Owner manages the SaaS platform, not daily school operations.

Required areas:
- Platform dashboard: active schools, users, account activation, service status, usage and platform revenue.
- School provisioning: create, verify, activate, suspend or archive an independent school tenant.
- Initial credentials: create only the School Owner and Account Manager invitations for a newly provisioned school. Send these through the platform-managed email service.
- Platform modules: define the module catalogue and enable/disable approved school ERP feature entitlements per school. Do not introduce unrelated business verticals or transportation operations.
- Platform security: platform administrator management, MFA policy, audit log review, suspicious activity, support access controls and service health.
- Platform revenue: default 1% revenue share on eligible transactions, statement generation and reconciliation once the transaction base is approved.
- Support: school onboarding, tickets, controlled support access and service announcements.

Restrictions:
- Do not create branches for a school.
- Do not silently add a subscription fee, taxes or transaction categories that are not approved.
- Support access to school data must be time-limited, justified and audited.

### 2.2 School Owner

The School Owner governs one school.

Required areas:
- School profile, branding, school timezone, academic policy configuration and school-wide settings.
- Staff governance, employee appointment oversight, account/role assignment governance and delegated authorities.
- School module configuration within the platform entitlements granted by Software Owner.
- Financial oversight, approval queues, budgets, fee/expense summaries and reconciliation visibility.
- Communication configuration, including school-owned WhatsApp Business API credentials where BYOK is approved.
- Biometric device oversight: view devices, connection status, health, assigned identity mapping status and integration settings.
- Security and audit visibility for school-scoped actions.
- School calendar, holidays, policy documents and announcements.

Restrictions:
- Exactly one campus; do not expose branch configuration.
- Cannot change platform-wide commission policy.
- School Owner countersign is not a required condition for a Principal-issued Transfer Certificate.
- Cannot bypass the hall-ticket fee gate.

### 2.3 Principal

The Principal owns academic and key student lifecycle decisions.

Required areas:
- Academic structure: sessions, classes, sections, subjects, grading configuration and class structure.
- Subject allocation matrix and teacher workload monitoring.
- Class Teacher assignment: assign one primary Class Teacher to every class section for an academic session; preserve assignment history.
- Academic calendar, syllabus/lesson-plan oversight and teacher leave approval where authorized.
- Student directory and academic profile views.
- Attendance overview and correction/audit visibility.
- Examination lifecycle: create exam cycles, define subjects and schedules, resolve timetable conflicts, allocate rooms, generate seating, assign invigilation and publish exam arrangements.
- Hall-ticket manager: preview eligible students, view fee-clearance failures, generate tickets only for eligible students and review ticket versions.
- Marks moderation and result finalization: review marks, resolve missing/invalid values, approve final result sets and publish them.
- Promotion & RE: monitor automated promotion, review students routed to RE, manually promote or retain RE cases with a mandatory reason and audit record.
- Transfer Certificates: generate, approve and issue TCs. TC issuance is a Principal-controlled action.
- Circulars, notices, discipline escalations, parent-teacher meeting coordination and academic reports.

Restrictions:
- Normal passing-student promotion must be automatic after result finalization; a manual “promote all” button cannot be a required step.
- A Principal may preview/reconcile/retry the promotion process but cannot duplicate promotion.
- Principal cannot generate or release a hall ticket when applicable fees remain unpaid.
- Do not add a mandatory School Owner TC countersign.
- Once a TC is issued, the student is excluded from active rosters and future promotion. Historical data remains.

### 2.4 Vice Principal

The Vice Principal manages delegated daily academic operations.

Required areas:
- Daily school/academic operations dashboard.
- Substitute teacher suggestions and authorized substitution tracking.
- Teacher absence and workload views.
- Syllabus completion, lesson-plan review and academic progress monitoring.
- Student attendance alerts and repeated-absence monitoring.
- Discipline incident queue and parent escalation desk.
- Exam invigilation coordination and seating/room operational views.
- PTM coordination, assembly/duty rosters, lab/activity room schedules and delegated Principal tasks.
- Daily operational reports.

Restrictions:
- Authority is limited to approved delegation scopes.
- Principal-only approvals (final results, RE decisions, TC issuance and final exam publication) remain Principal-controlled unless an explicit, audited delegation policy is defined.

### 2.5 Account Manager

The Account Manager operates approved identity and admission-handover workflows.

Required areas:
- Admission handover queue from Admission Officer.
- Review the submitted application and admission documents without re-entering already captured form data.
- Accept, reject or return an incomplete handover with a reason.
- On acceptance, create the operational student record and generate a unique school admission number.
- Create or match the student's parent/guardian identity.
- Student directory and parent/family directory.
- Duplicate-parent detection and merge/link workflow.
- Principal and Vice Principal account provisioning.
- Student and parent account credential queue.
- Bulk action: “Send All Pending Credentials”.
- Per-identity delivery status, retry controls, invite expiry, revoke and resend history.
- School WhatsApp BYOK integration configuration/verification where permitted, template/language selection and delivery logs.
- Email and WhatsApp invitation history.

Credential rules:
- Use single-use, expiring activation links. Never send a permanent password in email or WhatsApp.
- Student and Parent are separate identities and receive separate activation links.
- If the student and parent use the same registered phone number, both invitations may be sent to that number as separate, clearly identified messages.
- If a parent already has an active account, link the new student to that existing parent instead of creating another parent identity or sending a duplicate activation.
- If a parent account is already pending activation, do not create duplicate active invitations; retry the existing eligible invitation according to the delivery policy.
- The pending count counts outstanding invitation deliveries, not the number of people on an arbitrary assumption. A new student can add one student invitation and, only if a new parent identity needs activation, one parent invitation.
- A bulk send is idempotent. Retrying must not create duplicate active tokens or duplicate account records.
- Delivery states must only claim provider-confirmed results. “Read” is optional and only available if the provider reports it.

Restrictions:
- Account Manager uses approved role templates only.
- Cannot grant arbitrary permissions, self-elevate, edit financial ledger entries or approve marks/results.

### 2.6 Accountant

The Accountant owns financial records and processing.

Required areas:
- Fee structures, fee heads, class/student fee assignments, instalments, due dates and late-fee policies.
- Individual fee collection, online payment status, cash/cheque/bank/UPI recording where the school supports them, receipts and invoices.
- Student account ledger and defaulter follow-up.
- Scholarships, discounts and concession applications/approvals within configured limits.
- Refunds, reversals, chargebacks and adjustment history.
- Expenses, vouchers, vendors, purchase orders, goods-received notes and payable tracking.
- Chart of accounts, journals, general ledger, trial balance, profit/loss or income/expenditure statements, balance sheet, cash flow and bank reconciliation.
- Budget vs actuals and financial-year closing.
- Payroll financial processing and authorized disbursement based on HR-prepared payroll batches.
- Platform 1% commission statements, reconciliation and reversal visibility once eligibility scope is approved.
- Finance audit trail.

Financial invariants:
- Store money using integer minor units or exact decimal values; never use binary floating-point for money.
- Do not overwrite posted financial history. Use reversals/adjustments.
- Verify provider signatures and make webhook processing idempotent.
- A payment that is pending/initiated is not cleared.
- Hall-ticket eligibility uses the authoritative fee ledger state.
- A waiver/concession affects fee clearance only after it is approved and posted to the ledger.

Restrictions:
- HR owns employee case management and payroll preparation. Accountant receives the minimum HR data needed for financial processing.
- Library fines are posted to the central finance ledger; no separate untracked librarian balance.

### 2.7 Teacher

The Teacher workspace is limited to assigned classes, sections and subjects.

Required areas:
- Assigned classes and subject allocations.
- Class roster and permitted student profile details.
- Weekly timetable and invigilation schedule.
- Lesson plan builder, daily teaching diary and syllabus progress.
- Study materials and homework/assignment creation.
- Student submissions, grading feedback and return workflow.
- Class attendance view, repeated absence alerts and correction requests.
- Marks entry, practical/project marks, co-scholastic remarks and assessment submissions.
- Parent messages and PTM notes.
- Substitute schedule, leave application and self-attendance view.
- Read-only payslips and permitted library borrowing view.
- Class result package download.

Result export:
- One-click export creates a ZIP file.
- The ZIP contains one combined PDF for the selected class/result set.
- Exactly one student's result occupies each PDF page.
- There is no separate bulk PDF download action.
- The server authorizes the export, creates it asynchronously, stores it privately and serves it through an authorized download.
- The package is regenerated/versioned after authorized result changes.

Restrictions:
- No access to unassigned classes or subjects.
- Teachers enter and submit marks but do not finalize/publish the whole school's result.
- Teachers cannot directly edit raw biometric device events.

### 2.8 Student

Required areas:
- Own profile and school ID.
- Timetable, classes, subjects and teacher details permitted for the student.
- Assignments, study materials, submissions and feedback.
- Attendance history and permitted leave requests.
- Exam calendar and schedule.
- Hall ticket with room/seat details when fee clearance succeeds.
- Published report cards/results.
- Own fee dues, payment history and receipts.
- Library books, issue/return status and digital library resources.
- Circulars, notices, calendar and support/security settings.

Restrictions:
- A student sees only their own records.
- Hall-ticket download is blocked until the server confirms fee clearance.
- The client cannot bypass the fee gate by calling a different route.

### 2.9 Parent

Required areas:
- Family dashboard with all linked children.
- Child selector and child-specific academic/attendance details.
- Attendance alerts, published results, report cards and assignments.
- Fee dues, instalments, online payment and receipts.
- Hall-ticket availability and seating information when the child is eligible.
- Teacher directory/contact options within school policy.
- PTM booking, meeting details, school notices, calendar and helpdesk.
- Guardian profile, contact changes, access and notification preferences.

Family identity rules:
- One parent/guardian account can link to multiple children.
- Multiple distinct guardians can be authorized for one child/family.
- Each guardian has an explicit relationship and access status.
- Revoking a guardian relationship immediately removes that guardian's access to the student.
- Do not create duplicate accounts for the same real guardian identity.
- Do not combine two distinct parents into one credential/account merely because they share a phone number.

Restrictions:
- A parent can access only actively linked children.
- The parent cannot view internal moderation notes, private staff records or unlinked student data.

### 2.10 Librarian

Required areas:
- Book catalogue, authors, categories and copies.
- Inventory and stock verification.
- Member borrowing directory using minimum identity information.
- Issue, return, renew and reservation queue.
- Overdue tracking and fine calculation.
- Lost/damaged book workflow and write-off.
- Digital library/e-resources, periodicals and journals.
- Vendor book acquisition, library rules and loan limits.
- Reading-room attendance, popular titles and library reports.

Restrictions:
- Fine creation must produce a finance-linked charge in the central Finance Engine.
- Librarian cannot maintain a shadow financial ledger.
- Student identity visibility is limited to fields necessary for library operations.

### 2.11 Admission Officer

Required areas:
- Admission campaign and dates.
- Enquiry pipeline, lead/source tracking and follow-up reminders.
- New enquiry and application forms.
- Application review, document verification and missing-document requests.
- Entrance assessment and interview scheduling.
- Merit list, selection, waitlist and seat-capacity review.
- Provisional offer/fee information based on configured school policy.
- Admission confirmation and handover to Account Manager.
- Rejection/archive and withdrawal/refund coordination.
- Daily admission reports and campaign analytics.
- Previous-school TC verification.

Handover rules:
- Admission Officer completes and confirms the application.
- Admission Officer sends the full application packet to Account Manager.
- Account Manager accepts the handover.
- Account Manager acceptance creates the student operational record, admission number and parent/guardian link.
- Do not require duplicate form entry after handover.
- The handover state and every decision are auditable.

### 2.12 HR Manager

Required areas:
- Employee directory, recruitment, applicants and interview pipeline.
- Employee onboarding wizard, contracts, letters and documents.
- Shift/working-hours master and leave policy/balances.
- Staff attendance view, biometric device mapping status and monthly attendance freeze.
- Overtime/deduction adjustments subject to approved policy.
- Payroll preparation and handoff to Accountant.
- Performance appraisal, training/workshops and staff development.
- Grievance/disciplinary HR workflows.
- Resignation, notice period and exit.
- Statutory compliance/reporting within configured legal/accounting policy.
- Staff biometric device registration/mapping oversight where authorized.

Restrictions:
- HR prepares and validates payroll. Accountant handles authorized financial disbursement.
- Confidential HR case files are not generally visible to Accountant, Principal, Teacher or other staff roles.
- Staff attendance comes from the shared Attendance Engine; it is not a separate HR-only biometric system.

## 3. Shared domain workflows

### 3.1 Admission and account creation

Expected state flow:
\`Enquiry → Application Draft → Submitted → Documents Verified → Assessment/Interview (if required) → Selected/Waitlisted/Rejected → Admission Confirmed → Handover Pending → Account Manager Accepted → Student Active\`

The state machine must prevent:
- Accepting an incomplete handover.
- Creating two student records for the same accepted application.
- Generating duplicate admission numbers on retries.
- Creating duplicate parent accounts.
- Sending duplicate active activation invitations.

Admission numbers are unique for the lifetime of the school and are never reused after cancellation, withdrawal, transfer or TC issuance. Display format, prefix and sequence presentation remain open (PD-009); keep the human-readable format configurable without weakening the approved non-reuse invariant.

### 3.2 Attendance and biometric engine

- All students and all employee roles map into one school-wide person registry.
- Any number of compatible biometric machines can connect to one school.
- Device identity is mapped to a school person, not directly to a panel name.
- A machine can record a person whose ERP access is Student, Teacher, Principal, Vice Principal, Accountant, Librarian, Admission Officer, HR Manager, School Owner or other approved school employee.
- Device adapters normalize vendor-specific events.
- The Attendance Engine stores raw device events, idempotently deduplicates repeated transmissions and computes official attendance based on school policy.
- Support offline device buffering/sync only where the chosen hardware supports it.
- Track device health, last sync, clock drift and enrollment/mapping errors.
- Preserve an auditable correction history.
- Prefer device-side biometric matching; avoid central storage of raw biometric templates unless a verified hardware integration requires it and a separate privacy/security review approves it.
- Offer a non-biometric fallback where operationally required.

Universal device compatibility is not assumed. Hardware models and SDK/API/protocol must be selected before a real adapter is committed (PD-006).

### 3.3 Academic structure and Class Teacher assignment

- Principal creates/maintains academic sessions, classes, sections and subjects.
- Principal assigns one primary Class Teacher per class section and academic session.
- Subject Teachers are assigned separately from the primary Class Teacher role.
- Prevent two active primary Class Teachers for the same section/session unless the product explicitly supports co-teaching in a future approved change.
- Retain assignment history and effective dates.
- Teacher access is resolved from the current approved assignment, not from a client-submitted class ID.

### 3.4 Exam timetable generation

- Principal defines exam cycle, applicable classes, subjects, durations, date window and constraints.
- The system generates a draft timetable.
- Detect hard conflicts such as same class overlapping exams, teacher/invigilator conflicts and room collisions.
- Do not silently drop exams that cannot be scheduled.
- Explain unscheduled items and conflicts.
- Principal reviews and publishes the draft.
- Published versions are immutable; changes create a new version and audit record.

The exact optimisation objective and academic defaults remain configurable; do not embed assumed school rules.

### 3.5 Exam room allocation and shuffled seating

Room configuration:
- Principal enters room name, usable capacity and seat layout.
- A sitting must include at least two classes.
- Up to four additional classes are optional, giving a maximum of six classes in one sitting.
- Validate the total eligible candidate count against room capacity.
- Classes combined in one sitting must be compatible with the exam/time slot.

Seating:
- Shuffle students from the selected classes.
- Reduce adjacent same-class placement where the layout permits.
- Do not assign one student twice or one seat to two students.
- Save the generated plan as a versioned result.
- Reopening a published plan must never reshuffle it.
- Regeneration creates a new version and preserves the previous plan.
- Hall tickets automatically reflect the currently published seating version.
- If seating is changed after publication, regenerate affected ticket versions and notify authorized recipients.

### 3.6 Fee clearance and hall tickets

- The Finance Engine computes the authoritative applicable balance.
- Hall-ticket generation checks the finance result on the server.
- Hall-ticket download checks the finance result again; a cached/old eligibility result is insufficient.
- Only confirmed cleared payments and posted approved waivers/concessions can satisfy clearance.
- Pending, initiated or failed payments do not satisfy clearance.
- No manual override, Principal bypass, temporary release or warning-only mode exists.
- The ticket carries the published exam timetable, room, seat and seating-plan version.
- Every block/allow result is auditable with a reason code.

PD-005 must define which fee heads/installments apply to an exam and the cutoff date. The non-bypassable gate itself is not open for modification.

### 3.7 Marks, result finalization and ZIP package

- Teachers enter marks only for their assigned subjects/classes.
- Marks are validated against maximum marks, absence/exemption state and approved school grading policy.
- Moderation/verification and approval actions are permission-controlled and audited.
- Principal finalizes the official result set.
- Totals/percentages/grades use exact decimal/integer arithmetic and versioned grading configuration.
- Finalization creates a stable result version.
- Class Teacher can request a ZIP package for the authorized class/result set.
- ZIP contains one combined print-ready PDF with one student per page.
- No bulk PDF download button or alternative direct bulk-PDF endpoint.
- Build packages asynchronously; use private object storage, tenant authorization, access expiry, versioning and audit logs.
- If finalized results change through an approved correction, create a new result version and regenerate the package.

### 3.8 Promotion, RE and Transfer Certificate

Promotion:
- When final results are approved and finalized, automatically promote every eligible passing student.
- The promotion operation is idempotent and race-safe.
- TC-issued, withdrawn or otherwise inactive students are excluded.
- Students who fail configured promotion criteria are listed in the Principal RE queue.
- Principal manually decides RE promote/retain outcomes with a mandatory reason and audit history.
- Do not require a Principal click for normal passing-student promotion.

Transfer Certificate:
- Principal generates and issues the TC.
- No mandatory School Owner countersign.
- On TC issue, remove the student from active class/section rosters and future attendance/promotion workflows.
- Preserve academic, attendance, finance, document, result and TC history.
- Never reuse the admission number.
- A delayed/retried promotion job must re-check TC status before committing.

## 4. Shared technical services (not panels)

The implementation may create domain modules/services for:
- Identity and session integration.
- School tenancy and membership.
- Authorization and approved role templates.
- Student and guardian identity.
- Staff and HR.
- Admissions and account handover.
- Academic structure and timetable.
- Attendance and biometric adapters.
- Examinations, rooms, seating, hall tickets, marks and results.
- Promotion and TC lifecycle.
- Finance, accounting and payroll integration.
- Platform revenue share.
- Library and inventory.
- Communication, notifications and invitation delivery.
- Document/object storage.
- Audit, reporting and support.

These are code/domain boundaries, not independent microservices. Start as a modular monolith unless measured requirements justify a future ADR.

## 5. Cross-cutting requirements

### 5.1 Security and privacy
- Server-side deny-by-default authorization for every read and write.
- Tenant RLS on all tenant-owned data.
- Resource relationship checks for Parent, Student and Teacher.
- Field-level data minimization.
- Secure sessions, invitation tokens and provider secrets.
- CSRF protection where cookie auth is used; XSS prevention, input validation, safe output and rate limiting.
- Private file storage and authorized downloads.
- Audit critical actions without logging secrets or unnecessary PII.

### 5.2 Reliability and concurrency
- Transactions for multi-record operations.
- Idempotency for invitations, payment webhooks, attendance ingestion, bulk exports, promotion and retries.
- Unique constraints for admission numbers, seats, invitations and other race-prone identifiers.
- Background jobs must establish validated tenant context.
- Retryable jobs must re-check current state and authorization before side effects.

### 5.3 User experience
Every interactive screen must implement meaningful:
- Loading state.
- Empty state.
- Validation state.
- Success state.
- Failure/retry state.
- Forbidden state.
- Responsive behavior.
- Keyboard/focus/accessibility behavior.

Prototype buttons that do not map to approved backend behavior must be removed, disabled with an explanation, or implemented as a real operation. No fake “success” interactions.

### 5.4 Auditability
Sensitive operations must record:
- Actor identity.
- School/tenant.
- Operation and resource.
- Timestamp and correlation ID.
- Before/after state or a safe diff where appropriate.
- Decision/reason for approvals and rejections.
- Outcome.

## 6. Product decisions that remain open

See \`docs/decisions/open-decisions.md\`. The following block the affected implementation:
- Commission eligible transaction base and refund/reversal treatment.
- Exact fee heads and exam fee-clearance cutoff.
- Biometric hardware and device protocols.
- Email/WhatsApp provider, template and callback behavior.
- Staff account provisioning for roles outside the confirmed initial path.
- Grade-level passing, supplementary, grace-mark and retention policy.
- Accounting, tax, payroll and statutory configuration.
- Human-readable admission number format.

Do not block the first tenant-safe identity vertical slice on unrelated product decisions. Do not fabricate an answer when a decision affects money, privacy, identity, legal/tax treatment or irreversible student lifecycle actions.

## 7. Definition of complete

A feature is complete only when its:
1. Approved requirement and state transitions are documented.
2. Database model, constraints and migration are implemented.
3. API contract and authorization rules are implemented.
4. UI is connected to the real API and all states are handled.
5. Unit, integration and negative authorization tests pass.
6. Tenant-isolation/RLS tests pass where data is tenant-owned.
7. Audit, idempotency, retry and failure behavior are implemented where relevant.
8. Accessibility, responsive behavior and security checks are performed.
9. Documentation and operational notes are updated.
10. Full diff is reviewed and changes are committed in a focused PR.

Passing a visual checker does not mean the feature is functionally or security complete.
