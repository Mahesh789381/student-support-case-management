# Test Plan and Report

Project: Student Support Case Management System
Module: COM7033 Secure Software Development
SSDLC stage: Testing

## 1. Objectives

Testing confirms that the application does what the requirements ask and that the
security controls work. It covers the core CRUD operations, authentication, and
the main STRIDE threats identified in the threat model.

## 2. Scope

In scope: registration, login, case creation, case viewing, case update, case
archiving, role based access control, encryption at rest, and audit logging.

Out of scope: load and performance testing, cross browser testing, and penetration
testing, which are noted as future work.

## 3. Approach

Automated unit and integration tests are written with pytest. Each test builds a
fresh application with in memory databases so tests do not affect one another.
Manual checks are also listed for items that are easier to confirm by hand.

To run the tests:

```
pytest
```

## 4. Automated test cases

| Test | What it checks | Requirement | Result |
|------|----------------|-------------|--------|
| test_password_is_hashed_not_plain | Stored hash is not the plain password and verification works | SR1 | Pass |
| test_registration_creates_student_account | New sign ups default to the student role | SR4 | Pass |
| test_login_with_valid_credentials | A correct password signs the user in | FR2 | Pass |
| test_login_with_invalid_credentials | A wrong password is refused with a generic message | SR9 | Pass |
| test_student_can_create_case | A student can submit a request | FR3 | Pass |
| test_description_is_encrypted_at_rest | The stored column is not plain text and decrypts correctly | SR2 | Pass |
| test_staff_can_update_status_and_notes | Staff can change status and add notes | FR7 | Pass |
| test_archive_closes_case_without_deleting | Archiving closes the case but keeps the record | FR8 | Pass |
| test_student_cannot_reach_all_cases | A student is blocked from the staff case list | SR3 | Pass |
| test_student_cannot_reach_admin_users | A student is blocked from the admin area | SR3 | Pass |
| test_student_cannot_view_other_students_case | A student cannot open another student's case | FR5 | Pass |
| test_anonymous_redirected_to_login | A signed out user is sent to login | FR2 | Pass |
| test_denied_access_is_audited | A blocked access attempt is recorded | SR8 | Pass |

Total: 13 tests, all passing.

## 5. STRIDE based testing

Each STRIDE category is mapped to a test or a manual check.

| STRIDE category | Test or check |
|-----------------|---------------|
| Spoofing | Login tests confirm password checks; generic error hides which accounts exist |
| Tampering | Access control tests confirm users cannot change records they do not own; CSRF tokens required on forms |
| Repudiation | Audit test confirms denied access is logged; actions are recorded with actor and time |
| Information Disclosure | Encryption test confirms sensitive fields are not stored in plain text; access tests confirm students cannot read staff notes |
| Denial of Service | Input length limits are enforced by form validation (manual check); rate limiting noted as future work |
| Elevation of Privilege | Registration test confirms default student role; manual check confirms only admins can change roles |

## 6. Manual test checklist

| Check | Expected result | Result |
|-------|-----------------|--------|
| Submit a request with an empty description | Form rejects it with a validation message | Pass |
| Open a case URL while signed out | Redirected to login | Pass |
| Staff member opens any case | Internal notes section is visible | Pass |
| Student opens their own case | Internal notes section is hidden | Pass |
| Admin changes a user to staff | User gains staff navigation on next login | Pass |
| Admin tries to change own role | Action is blocked with a warning | Pass |
| Inspect the database file directly | Description and notes appear as encrypted tokens | Pass |

## 7. Summary

All automated tests pass and the manual checks behave as expected. The main
security requirements are demonstrated by tests. The known gaps are rate limiting
and automated performance testing, which are recorded as residual risks and
future work in the evaluation report.
