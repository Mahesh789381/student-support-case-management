# Evaluation Report

Project: Student Support Case Management System
Module: COM7033 Secure Software Development
SSDLC stage: Evaluation and Maintenance

## 1. Introduction

This report evaluates how well the delivered system meets the business and
security requirements, reviews how effectively the controls mitigate the
identified risks, discusses residual risks and trade-offs, and reflects on the
ethical responsibilities involved.

## 2. How well the requirements were met

All of the Must priority functional requirements were delivered and are
demonstrated by the test suite. Students can register, sign in, submit requests
and track their own cases. Staff can manage all cases, add internal notes and
archive cases. Administrators can manage users and view the audit log. The
security requirements SR1 to SR10 are all addressed in the implementation, and
the main ones are backed by automated tests.

## 3. Effectiveness of the security controls

| Control | Threat addressed | Assessment |
|---------|------------------|------------|
| Password hashing | Spoofing, credential theft | Effective. Passwords are never stored in plain text and this is tested. |
| Field encryption at rest | Information disclosure | Effective for the two most sensitive fields. Confirmed by a test that inspects the stored value. |
| Role based access control | Elevation of privilege, disclosure | Effective. Enforced on the server and covered by several tests. |
| Default student role | Elevation of privilege | Effective. New accounts cannot self grant higher access. |
| CSRF protection | Tampering | Effective. Tokens are required on all state changing forms. |
| Input validation | Tampering, denial of service | Effective for format and length. Reduces malformed input. |
| Audit log | Repudiation | Effective. Key actions, including denied access, are recorded. |
| Secure session cookie | Spoofing, disclosure | Effective. HttpOnly and SameSite set, Secure available for HTTPS. |
| Separate databases | Disclosure, blast radius | Partially effective. It separates the stores but both sit on the same host in this build. |

## 4. Residual risks and trade-offs

- No login rate limiting. Brute force attempts are still possible. This was a
  trade-off to keep the build focused, and the recommended fix is a limiter such
  as Flask-Limiter. This is the most important remaining gap.
- Symmetric key management. The field encryption key is held in an environment
  file during development. In production it should be in a secrets manager. If the
  key is lost, the encrypted data cannot be recovered, so key backup is essential.
- Field level encryption rather than full database encryption. This protects the
  most sensitive fields while keeping the system simple, but other columns such as
  the student name are not encrypted. This was a deliberate balance between
  protection and operational simplicity.
- Single host deployment. The two databases are separated logically but run on the
  same machine, so a full host compromise still reaches both. Separating them onto
  different hosts would reduce this but adds cost and complexity.
- Usability and security balance. The minimum password length and session timeout
  add a little friction but were judged worthwhile given the sensitivity of the
  data.

## 5. Ethical reflection

The system handles disclosures that can be deeply personal, including wellbeing
and financial distress. This creates a strong ethical duty to protect
confidentiality and to limit who can see the information. The design reflects this
through encryption, least privilege and strict access control. Transparency and
accountability are supported by the audit log, which records who acted on a case.
Keeping records through archiving rather than deletion supports accountability but
must be balanced against data protection principles such as not keeping data
longer than needed, so a real deployment should add a retention policy.

## 6. Comparison with alternatives

- MongoDB could have been used instead of SQLite. SQLite with SQLAlchemy was
  chosen because it is simple to run, fits the scale of the service, and makes the
  separate database requirement easy to show through binds.
- A third party identity provider could handle authentication. Building it in kept
  the project self contained and made the security controls easier to demonstrate,
  at the cost of features such as multi factor authentication.

## 7. Future improvements

- Add login rate limiting and account lockout.
- Add multi factor authentication for staff and admin accounts.
- Add email notifications when a case changes status.
- Move key management to a secrets manager and add automated dependency scanning.
- Add a data retention and deletion policy.

## 8. Conclusion

The system meets the core business and security requirements and demonstrates a
secure development process across the SSDLC. The controls are effective against
the main threats identified through STRIDE, and the remaining risks are understood
and documented. With the improvements above, in particular rate limiting and
stronger key management, the system would be suitable for a real pilot within the
Student Support Service.
