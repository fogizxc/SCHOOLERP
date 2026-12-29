# Permission Model

## Principles

- Authorization is enforced by the API and database, never by the sidebar alone.
- Deny by default.
- A user must have an active identity, active school membership, the correct role capability, and access to the specific resource.
- School/tenant scope is derived server-side from validated membership. Never trust a client-supplied school ID.
- Use role-based capabilities plus resource relationships and workflow state. Do not create an unrestricted generic permission editor.
- Every sensitive approval, role assignment, export, financial change, and student-lifecycle action is audited.
- The exact action-level matrix must be converted to executable tests before production.

## Authorization decision inputs

For a protected operation evaluate:
1. Authenticated identity and valid session.
2. Active membership in the selected independent school.
3. Assigned approved role template(s).
4. Capability for the requested action.
5. Resource relationship (assigned class, linked child, owned school, assigned device, etc.).
6. Workflow state and required approval authority.
7. Data classification and field-level restrictions.

A role alone is not sufficient for a relationship-scoped resource.

## Panel authority baseline

| Panel | May manage | May approve/finalize | Explicit restrictions |
|---|---|---|---|
| Software Owner | Platform schools, initial School Owner/Account Manager invitations, platform modules, platform administrators, platform commission policy | Platform-level activation/suspension and platform governance | No routine school academic/finance operations |
| School Owner | School profile/configuration, school role templates/assignments, staff governance, device connections, school policies | School-level approvals, appointments, financial oversight | Cannot change platform-wide commission policy; no branches |
| Principal | Academic structure, class teacher assignments, exams, timetable, seating, student lifecycle and school notices | Final results, RE decisions, TC issuance, exam/timetable/seating publication | Cannot bypass fee gate; no mandatory TC countersign |
| Vice Principal | Delegated academic/operational coordination, substitutions, attendance/discipline review | Only explicitly delegated approvals | Cannot assume Principal-only authority by default |
| Account Manager | Approved admission handover acceptance, student/parent records, Principal/VP accounts, invitation queue | Accept/reject/return admission handovers within defined scope | Cannot grant arbitrary privileges, edit finance ledger, approve marks/results |
| Accountant | Fees, invoices, payments, receipts, refunds, accounting, expenses, banking, approved payroll disbursement | Financial approvals within configured limits | Cannot change platform commission policy or confidential HR case files |
| Teacher | Assigned classes/sections/subjects, lesson plans, assignments, attendance views, authorized marks entry | Submit marks/assessment for review | No raw biometric edits; no final result publication; no unassigned class access |
| Student | Own profile, timetable, assignments, attendance, hall ticket, seating, results, fees, library | Own submissions and permitted requests | No access to another student's records |
| Parent | Linked children's permitted school data, payments, requests, messages | Parent-submitted requests/consents | No access to unlinked students; access is relationship and consent scoped |
| Librarian | Library catalogue, stock, circulation, reservations, fines, digital resources | Library workflow decisions within policy | Fines post to Finance Engine; no independent ledger |
| Admission Officer | Enquiries, applications, applicant docs, assessment/interview, shortlist, waitlist, seat recommendation | Admission decisions only within configured authority; otherwise recommends | Does not accept operational account handover |
| HR Manager | Employee records, recruitment, onboarding, staff attendance, leave, shifts, payroll preparation, performance, exit | HR workflow decisions within school policy | Does not perform financial disbursement; restricted student data |

## Resource scoping

- Teacher: assigned class, section, subject, timetable, and permitted students only.
- Parent: active guardian relationship to each student; relationship revocation immediately affects access.
- Student: self only.
- Librarian: school library membership and library-owned records; limited identity fields for circulation.
- Accountant: financial records and minimum staff identity fields needed for payroll.
- HR Manager: employee records, restricted HR documents, and payroll preparation data.
- Vice Principal: only delegated scopes; store delegation authority and expiry.
- School Owner: school-wide administrative access, except platform-only controls.
- Software Owner: platform scope; school data access must be controlled, justified, and audited.

## Role assignment and privilege boundaries

- Software Owner manages platform role templates.
- School Owner assigns school-level role templates and approved staff access.
- Account Manager may select only approved identity/account templates required for its provisioning workflow.
- Account Manager cannot create roles, edit permission definitions, grant cross-panel permissions, or self-elevate.
- Teachers, students, parents, Librarian, Admission Officer, HR Manager, Accountant, Principal, and Vice Principal cannot self-assign roles.
- Any exceptional delegation must specify actor, recipient, scope, expiry, reason, and audit record. Avoid one-off bypass flags.

## Field-level restrictions

Do not return entire records when a panel only needs a subset.
Examples:
- Accountant may see approved payroll amounts and payment references but not confidential HR case notes.
- Teacher may see relevant student contact/academic details but not full financial ledgers or confidential counselling/HR data.
- Librarian may see identity and contact fields required for book issue, not full student/parent profile.
- Parent may see published results and permitted records only, not moderation notes or internal staff comments.

## Implementation requirements

- Encode capabilities centrally and reuse them in route guards/domain services.
- Check permission again inside the domain operation for sensitive writes; UI hiding is not authorization.
- Apply RLS/tenant constraints independently of role permissions.
- Test positive and negative authorization for every API capability.
- Audit denials for suspicious/high-risk access without leaking sensitive data.
