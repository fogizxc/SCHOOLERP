# VidyaLedger — Panel Responsibilities

This is the ownership index for the 12 approved panels. Detailed page-level UI is in the Stitch reference; server authorization must be implemented from the permission model, not inferred from the sidebar.

| Panel | Primary responsibility | Must not own |
|---|---|---|
| Software Owner | SaaS platform, independent school provisioning, initial School Owner/Account Manager invitations, platform modules, platform security/support, 1% commission policy | Daily school academic/finance operations |
| School Owner | One school's configuration, staff governance, permission policy, device oversight, school-level financial/operational approvals | Platform-wide tenant administration |
| Principal | Academic leadership, class teacher assignment, student lifecycle decisions, examinations, hall tickets, final result approval, RE decisions, TC issuance | Arbitrary platform settings or bypassing fee clearance |
| Vice Principal | Delegated academic/operational coordination, teacher substitutions, syllabus and attendance monitoring, examination coordination | Principal-only final decisions unless explicitly delegated |
| Account Manager | Admission handover acceptance, student/parent records, Principal/Vice Principal account provisioning, secure invitation queue and bulk delivery | Arbitrary role grants, financial ledger changes, marks/result approval |
| Accountant | Fee structures, invoices, payments, receipts, expenses, accounting, banking, approved payroll financial processing, commission reconciliation | HR case management or changing platform commission rules |
| Teacher | Assigned classes/subjects, lesson plans, homework, submissions, attendance review, assessment and authorized marks entry, parent academic communication | Raw biometric event edits, unassigned class records, final result publication |
| Student | Own learning, timetable, assignments, attendance, hall ticket, seating, results, fees, library, support | Other students' information |
| Parent | Linked children, attendance, academic progress, hall tickets, fee payment, school communication and requests | Unlinked student information or school admin actions |
| Librarian | Catalogue, inventory, issue/return, reservations, library fines, digital library | Untracked fee collection or general financial ledger |
| Admission Officer | Enquiries, applications, document verification, assessments/interviews, selection, waitlist, seat allocation, admission confirmation and handover | Operational student account acceptance/credential delivery |
| HR Manager | Employee lifecycle, recruitment, onboarding, staff attendance administration, leave/shifts, payroll preparation, performance, exit | Financial disbursement or unrestricted access to student academic records |

## Shared modules

Shared backend services are accessed through role-specific capabilities; they are not new panels:
- Identity and school membership.
- Student and guardian identity.
- Attendance and biometric device adapters.
- Academic structure and timetable.
- Examination, hall-ticket, seating, marks, and results.
- Promotion and TC lifecycle.
- Finance and platform revenue.
- HR/payroll.
- Library and inventory.
- Communications, notifications, documents, reporting, audit, and support.
