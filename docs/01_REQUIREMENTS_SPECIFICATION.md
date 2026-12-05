# Requirements Specification

Project: Student Support Case Management System
Module: COM7033 Secure Software Development
SSDLC stage: Requirements Analysis

## 1. Introduction

A university Student Support Service manages student requests about wellbeing,
academic support, financial concerns, disability support and accommodation
issues. The service currently relies on email and spreadsheets, which has led to
security concerns, weak auditing and inconsistent case handling. This document
sets out the functional, security and ethical requirements for a secure web
application that replaces that approach.

## 2. Stakeholders

| Stakeholder | Interest in the system |
|-------------|------------------------|
| Students | Submit support requests and follow their progress |
| Support staff | Manage cases, record notes, move cases through to resolution |
| Service administrator | Oversee users, assign roles, review the audit trail |
| University (data controller) | Legal responsibility for protecting personal data |
| IT and security team | Safe operation, maintenance and incident response |

## 3. Business objectives

- Give students a single, reliable place to ask for support.
- Give staff a consistent process for handling cases from start to finish.
- Keep sensitive personal information confidential and protected.
- Provide a clear audit trail so actions can be traced and accounted for.
- Replace informal email and spreadsheet handling with a controlled system.

## 4. Functional requirements

Each requirement has an identifier and a priority (Must, Should, Could).

| ID | Requirement | Priority |
|----|-------------|----------|
| FR1 | A visitor can register for a student account. | Must |
| FR2 | A registered user can sign in and sign out. | Must |
| FR3 | A student can submit a support request with a category and description. | Must |
| FR4 | A student can view a list of their own requests and open any one of them. | Must |
| FR5 | A student can only see their own cases, never another student's. | Must |
| FR6 | Staff can view all cases and filter them by status and category. | Must |
| FR7 | Staff can update a case status, assign it to a staff member and add internal notes. | Must |
| FR8 | Staff can archive (close) a case without deleting the record. | Must |
| FR9 | Internal staff notes are visible only to staff and administrators. | Must |
| FR10 | An administrator can view all users and change a user role. | Must |
| FR11 | An administrator can view the audit log. | Should |
| FR12 | The system assigns a unique reference to each case. | Should |
| FR13 | The dashboard shows a role appropriate summary. | Should |

## 5. Data requirements

The core data entities are the user and the support case, based on the scenario
dataset.

Support case attributes: reference, student (name, number, course), category,
description, status, submission date, last updated date, assigned staff, and
internal staff notes.

Case categories: Academic, Financial, Wellbeing, Disability, Accommodation,
Other.

Case statuses: New, In Progress, Awaiting Student, Closed.

## 6. Data sensitivity classification

| Data | Classification | Justification |
|------|----------------|---------------|
| Passwords | Secret | Must never be recoverable |
| Request description | Highly sensitive | May reveal health, financial or personal distress |
| Internal staff notes | Highly sensitive | Case handling details, staff only |
| Student name, number, course | Personal | Identifies an individual |
| Status, category, dates | Internal | Operational, lower sensitivity |
| Audit log | Internal | Needed for accountability |

## 7. Security requirements

These are derived directly from the business and data requirements above.

| ID | Requirement | Derived from |
|----|-------------|--------------|
| SR1 | Passwords must be stored as salted hashes, never in plain text. | Secret data, FR2 |
| SR2 | Highly sensitive case fields must be encrypted at rest. | Data classification, FR3, FR7 |
| SR3 | Access must be controlled by role, enforced on the server. | FR5, FR6, FR9, FR10 |
| SR4 | New accounts must default to the lowest privilege (student). | FR1, least privilege |
| SR5 | All state changing forms must be protected against CSRF. | FR3, FR7, FR10 |
| SR6 | All user input must be validated on the server. | FR3, FR7 |
| SR7 | Sessions must expire and use secure cookie settings. | FR2, confidentiality |
| SR8 | Key actions must be recorded in an audit log. | FR11, accountability |
| SR9 | Failed logins must not reveal whether an account exists. | SR1, confidentiality |
| SR10 | User accounts and case records should be stored separately. | Data separation, scenario |

## 8. Ethical and legal requirements

- The system handles special category and sensitive personal data, so it must
  follow data protection principles: collect only what is needed, keep it
  secure, and limit access to those who need it.
- Students must be able to trust that their disclosures stay confidential, which
  supports the duty of care the service owes them.
- Actions on cases must be accountable and traceable, which the audit log
  supports.
- Access to sensitive notes must follow the principle of least privilege.

## 9. Non functional requirements

| ID | Requirement |
|----|-------------|
| NFR1 | The interface should be clear and usable for students under stress. |
| NFR2 | The system should respond quickly for typical case volumes. |
| NFR3 | The codebase should be maintainable, commented and tested. |
| NFR4 | The system should be straightforward to deploy securely. |

## 10. Assumptions and constraints

- The application is built with Python, Flask and SQLite, as required by the
  brief.
- Email notifications and single sign on are out of scope for this assessment.
- The service operates within one university and a modest number of concurrent
  users.
