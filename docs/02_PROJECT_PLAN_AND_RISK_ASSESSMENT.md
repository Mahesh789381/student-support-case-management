# Project Plan and Risk Assessment

Project: Student Support Case Management System
Module: COM7033 Secure Software Development
SSDLC stage: Planning

## 1. Approach

The project follows the Secure Software Development Lifecycle. Security is
considered at every stage rather than added at the end. Work is organised into
milestones that map onto the SSDLC stages, and version control with GitHub is
used throughout so progress is visible in the commit history.

## 2. Milestones

| Milestone | Deliverable | Output |
|-----------|-------------|--------|
| M1 Requirements | Requirements specification | Functional, security and ethical requirements |
| M2 Planning | Project plan and risk assessment | Milestones, resources, preliminary threats |
| M3 Design | Design document | Architecture, diagrams, trust boundaries |
| M4 Implementation | Flask application and GitHub repository | Working secure application |
| M5 Testing | Test plan and reports | Unit tests and threat based testing |
| M6 Deployment | Deployment guide | Secure setup instructions |
| M7 Evaluation | Evaluation report | Review of security effectiveness and ethics |

## 3. Resources

- Python 3 and Flask for the web application.
- SQLite with SQLAlchemy for storage.
- Flask-Login, Flask-WTF, WTForms and the cryptography library for security
  controls.
- pytest for automated testing.
- Git and GitHub for version control.
- A development machine running Windows.

## 4. Preliminary threat analysis

Before implementation, the main threats were identified at a high level so they
could guide the design. They are expanded fully in the threat model.

| Threat area | Concern | Early mitigation decision |
|-------------|---------|---------------------------|
| Authentication | Weak or stolen passwords | Hash passwords, use a login form |
| Authorisation | Users reaching data they should not | Role based access control |
| Data exposure | Sensitive notes read from the database | Encrypt sensitive fields at rest |
| Web attacks | CSRF and injection through forms | CSRF tokens, validation, ORM queries |
| Accountability | Actions cannot be traced | Audit log of key actions |

## 5. Risk assessment

Likelihood and impact are rated Low, Medium or High. The risk level is the
combination of the two.

| ID | Risk | Likelihood | Impact | Risk | Mitigation |
|----|------|------------|--------|------|------------|
| R1 | Sensitive student data disclosed | Medium | High | High | Field encryption, access control, least privilege |
| R2 | Account compromise through weak passwords | Medium | High | High | Password hashing, minimum length, generic login errors |
| R3 | A student views another student's case | Medium | High | High | Ownership checks on every case view |
| R4 | CSRF forces an unwanted action | Medium | Medium | Medium | CSRF tokens on all forms |
| R5 | Privilege escalation to staff or admin | Low | High | Medium | Default student role, admin only role changes |
| R6 | Loss of the encryption key | Low | High | Medium | Key held outside source control, backup guidance |
| R7 | Brute force login attempts | Medium | Medium | Medium | Residual risk, rate limiting recommended |
| R8 | Data loss or corruption | Low | Medium | Low | Database backups, archive instead of delete |
| R9 | Scope creep delaying delivery | Medium | Medium | Medium | Fixed milestones and prioritised requirements |

## 6. Residual risks carried into later stages

- Login rate limiting is not implemented and remains a medium risk.
- Key management relies on an environment file during development, which should
  move to a secrets manager in production.

These are revisited in the evaluation report.
