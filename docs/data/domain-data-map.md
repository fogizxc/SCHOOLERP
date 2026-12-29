# Domain Data Map — VidyaLedger

Status: conceptual ownership map for implementation. This is deliberately not a premature physical schema. Convert each domain slice into concrete tables, constraints and migrations when implementing it. Record material choices as ADRs.

## 1. Global ownership rule

- Every school-owned record belongs to exactly one \`school_id\`.
- A school is one tenant and has exactly one campus.
- Platform records are separate from school-owned records.
- A foreign key must never permit an entity from School A to be linked to a tenant-owned entity in School B.
- Do not introduce branch IDs.
- Runtime queries must run under validated server-side school context and PostgreSQL RLS.

## 2. Identity and membership

Conceptual records:
- \`UserIdentity\`: login identity owned by the selected maintained authentication library.
- \`School\`: one independent school tenant.
- \`SchoolMembership\`: a user's membership in a school.
- \`RoleTemplate\`: Software Owner-managed platform template or School Owner-governed school template.
- \`RoleAssignment\`: approved assignment of a role template to a membership.
- \`Invitation\`: hashed, single-use activation token metadata, expiry and status.
- \`Session\`: managed by the selected authentication implementation.
- \`AuditEvent\`: security-sensitive actor/action/resource/outcome history.

Do not create a separate login account for every panel. A login identity, school membership, role assignment and school person record are distinct concepts. Do not assume one human has only one role or one account without a product decision.

## 3. School people

Conceptual records:
- \`Student\`: school-owned student lifecycle/profile.
- \`Guardian\`: a real parent/guardian identity, deduplicated across children.
- \`StudentGuardianRelationship\`: relationship type, primary contact, consent, access state and effective dates.
- \`Employee\`: school-owned staff/employee master record.
- \`EmployeeAppointment\`: job/role appointment and effective dates.
- \`PersonAccountLink\`: explicit link between a student/employee/guardian person and an authenticated user identity where applicable.

Constraints:
- Admission number is unique in the approved school scope and never reused.
- One Guardian can relate to many Students.
- One Student can have multiple distinct Guardians.
- Duplicate invitation retries must not create duplicate UserIdentity/Guardian rows.
- A TC/withdrawal is a lifecycle state, not destructive deletion.

## 4. Academic structure

Conceptual records:
- \`AcademicSession\`
- \`Class\`
- \`Section\`
- \`Subject\`
- \`ClassSectionSubject\` or equivalent allocation relation
- \`StudentEnrollment\` with effective dates and lifecycle status
- \`ClassTeacherAssignment\` with session, section, teacher and effective dates
- \`TeacherSubjectAssignment\`
- \`AcademicCalendarEvent\`
- \`Timetable\` and \`TimetableVersion\`
- \`TimetableSlot\`

Constraints:
- Exactly one active primary Class Teacher per section/session unless a future approved co-teaching rule is added.
- Teacher assignments are school-scoped and effective-dated.
- Student class membership is historical; promotion creates the next enrollment rather than overwriting history.
- Class/section tables are not branches/campuses.

## 5. Attendance and biometric integration

Conceptual records:
- \`AttendanceDevice\`: school-scoped device registry, vendor/model/protocol and health state.
- \`DeviceCredential\`: encrypted credential reference/secret material.
- \`DevicePersonMapping\`: maps device-local person identifier to a school Person; unique per device/local identity.
- \`RawAttendanceEvent\`: immutable source event with source identifier, event time, receive time, direction and device reference.
- \`AttendanceDayRecord\` or equivalent calculated attendance result.
- \`AttendancePolicy\`: shifts, lateness, early departure, half-day, leave and holiday policy.
- \`AttendanceCorrection\`: authorized correction/reason/actor/audit.

Constraints:
- Device mapping resolves to a school person, not a panel label.
- Multiple devices feed one school's Attendance Engine.
- Deduplicate provider/device retries using a stable source key.
- Preserve raw event history; corrections do not rewrite the source event.
- All these records carry school ownership/RLS.
- Do not centralize raw biometric templates by default.

## 6. Exams, rooms, seating and results

Conceptual records:
- \`ExamCycle\`, \`ExamSubject\`, \`ExamSchedule\`, \`ExamScheduleVersion\`
- \`ExamRoom\` with room name, capacity and seat layout
- \`ExamRoomClassSelection\` (2 mandatory classes plus up to 4 optional)
- \`ExamSitting\`
- \`SeatingPlan\` and \`SeatingPlanVersion\`
- \`SeatAssignment\`
- \`InvigilationAssignment\`
- \`HallTicket\` / \`HallTicketVersion\`
- \`FeeClearanceEvaluation\` or auditable clearance result
- \`MarksEntry\`, \`MarksModeration\`, \`ResultSet\`, \`StudentResult\`
- \`ResultExportJob\` and \`StoredArtifact\`

Constraints:
- One student can occupy at most one seat per sitting.
- One room/seat can be assigned to at most one student per sitting.
- Candidate count cannot exceed usable room capacity.
- Published timetable/seating versions are stable and immutable.
- Hall-ticket creation and download re-check authoritative fee clearance.
- A ticket refers to the currently published sitting/seating versions.
- Result data is versioned after approved corrections.
- Export artifacts are private and tenant-scoped.

## 7. Student lifecycle

Conceptual records:
- \`AdmissionApplication\`
- \`AdmissionHandover\`
- \`AdmissionNumberSequence\` or safe allocation mechanism
- \`PromotionBatch\` / \`PromotionDecision\`
- \`RECase\` / \`REDDecision\`
- \`TransferCertificate\`
- \`StudentLifecycleEvent\`

Constraints:
- Account Manager accepting an admission handover is idempotent.
- Final result finalization initiates automatic promotion for eligible passing students.
- RE decisions require Principal authority, reason and audit.
- TC issue immediately prevents active enrollment and future promotion, with past records preserved.
- Delayed/retried background work rechecks current lifecycle status.

## 8. Finance and platform revenue

Conceptual records:
- \`FeeStructure\`, \`FeeAssignment\`, \`Invoice\`, \`InvoiceLine\`
- \`Payment\`, \`PaymentAttempt\`, \`PaymentProviderEvent\`
- \`Receipt\`
- \`LedgerAccount\`, \`JournalEntry\`, \`JournalLine\`
- \`FinancialAdjustment\`, \`Refund\`, \`Reversal\`, \`Chargeback\`
- \`Scholarship\`, \`Concession\`, \`Waiver\`
- \`Expense\`, \`Vendor\`, \`PurchaseOrder\`, \`GoodsReceipt\`
- \`BankReconciliation\`
- \`PayrollBatch\`, \`PayrollLine\`, \`Disbursement\`
- \`PlatformCommissionPolicy\`, \`CommissionEntry\`, \`CommissionStatement\`

Constraints:
- Money uses integer minor units or exact decimals, with documented rounding.
- Posted financial history is not destructively overwritten.
- Payment and webhook processing is idempotent and signature-verified.
- A waiver/concession changes hall-ticket eligibility only after the appropriate authoritative ledger posting.
- Commission calculation remains blocked until eligible transaction scope is confirmed.
- All financial tables are tenant-scoped except platform commission settlement records, which must retain both platform ownership and the source school reference.

## 9. HR and payroll

Conceptual records:
- \`RecruitmentApplication\`, \`EmployeeDocument\`, \`EmploymentContract\`
- \`Shift\`, \`LeavePolicy\`, \`LeaveRequest\`
- \`PayrollPreparation\`, \`PayrollBatch\`
- \`PerformanceReview\`, \`TrainingEvent\`, \`HRCase\`, \`ExitRecord\`

Constraints:
- HR confidential records have narrower access than general employee records.
- HR prepares payroll; Accountant performs authorized financial disbursement.
- Payroll records preserve the source period and approval chain.

## 10. Library

Conceptual records:
- \`LibraryTitle\`, \`BookCopy\`, \`LibraryMember\`
- \`Loan\`, \`Reservation\`, \`LibraryFine\`, \`DigitalResource\`
- \`Acquisition\`, \`StockAudit\`

Constraints:
- Library fine is a charge routed to the Finance Engine.
- Do not maintain a duplicate financial balance.
- Digital resources and downloads are access-controlled and school-scoped.

## 11. Communication, files and audit

Conceptual records:
- \`MessageTemplate\`, \`OutboundMessage\`, \`DeliveryAttempt\`, \`ProviderCallback\`
- \`Notification\`
- \`DocumentMetadata\`, \`StoredArtifact\`
- \`AuditEvent\`
- \`BackgroundJob\` using the selected minimal job mechanism

Constraints:
- Provider tokens are encrypted and never returned after save.
- Message/invitation retries are idempotent.
- Provider status labels reflect actual callbacks only.
- Documents and generated results are stored privately with random object keys.
- Audit events exclude secrets and unnecessary personal data.

## 12. Database implementation rules

- Use composite tenant-aware foreign keys where needed to prevent cross-school links.
- RLS policies default-deny without validated tenant context.
- Runtime DB credentials cannot bypass RLS.
- Use transactions for multi-entity state transitions.
- Add database uniqueness/check constraints for critical invariants.
- Background jobs establish school context within their own transaction.
- Do not create tables or columns for features that are not in approved scope.
- Do not introduce a generic event store, CQRS, microservice database-per-domain or a workflow framework without an ADR and measured requirement.

This map is the starting point for concrete schema design. The first implementation slice only needs the identity/school/membership/audit foundation; add the remaining entities when their vertical slices begin.
