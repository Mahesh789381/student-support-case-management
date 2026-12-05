# Threat Model and Security Design

This document applies the STRIDE framework to the Student Support Case
Management System, defines the trust boundaries, and links each threat to a
concrete security control in the application.

## Data classification

The system holds several kinds of data at different sensitivity levels.

| Data | Sensitivity | Reason |
|------|-------------|--------|
| Student name, student number, course | Personal | Identifies an individual |
| Support request description | Highly sensitive | May include wellbeing, financial or health details |
| Internal staff notes | Highly sensitive | Case handling notes, staff only |
| Case status, category, dates | Internal | Operational data |
| Passwords | Secret | Must never be recoverable |
| Audit log | Internal | Records accountability information |

The support request description and the internal staff notes are the most
sensitive fields, so they are encrypted at rest.

## Trust boundaries

There are three main trust boundaries:

1. Between the user browser and the application. Anything coming from the
   browser is untrusted and is validated on the server.
2. Between the application logic and the data stores. Sensitive fields are
   encrypted before they cross into the database.
3. Between roles inside the application. Students, staff and admins have
   different privileges, and the boundary between them is enforced by the access
   control layer.

## STRIDE analysis

### Spoofing
Threat: an attacker pretends to be another user to read their cases.
Controls: login with salted password hashes, server side sessions managed by
Flask-Login, and a generic error message on failed login so valid accounts
cannot be enumerated.

### Tampering
Threat: a user modifies form data or another user's case.
Controls: CSRF tokens on all forms, server side validation of all input, and
access checks that confirm the current user owns or is allowed to edit the
record before any change is saved.

### Repudiation
Threat: a user denies performing an action such as changing a case.
Controls: an append only audit log records logins, case creation and updates,
archive actions, role changes and denied access attempts, with actor, time and
IP address.

### Information Disclosure
Threat: sensitive request details or staff notes are exposed.
Controls: field level encryption at rest for the description and staff notes,
role based access so students cannot see staff notes or other students' cases,
and security headers that reduce client side leakage.

### Denial of Service
Threat: the service is overwhelmed or abused.
Controls: input length limits reduce oversized payloads, and the design notes
recommend login rate limiting and a production web server behind HTTPS. Rate
limiting is a known residual risk (see below).

### Elevation of Privilege
Threat: a student gains staff or admin access.
Controls: new accounts are always created as students, roles can only be changed
by an administrator, and every protected view checks the required role on the
server. An admin cannot remove their own admin role.

## Residual risks and trade-offs

- No login rate limiting yet, so brute force attempts are possible. Adding a
  limiter such as Flask-Limiter would reduce this.
- The encryption key is symmetric and stored in the environment. A production
  deployment should hold it in a dedicated secrets manager.
- The development server is single process and not hardened. Deployment should
  use a production server over HTTPS.
- Stronger confidentiality (for example database level encryption) would add
  operational cost, so field level encryption was chosen as a balance between
  protecting the most sensitive fields and keeping the system simple to run.
