# Design Document

Project: Student Support Case Management System
Module: COM7033 Secure Software Development
SSDLC stage: Design

## 1. Architecture overview

The application uses a layered structure built around the Flask application
factory pattern. Requests flow from the browser, through the routing and access
control layer, into the application logic, and finally to two separate
databases. Sensitive fields are encrypted before they reach storage.

```mermaid
flowchart TD
    Browser[User browser]
    subgraph App[Flask application]
        Routes[Routes and blueprints]
        Access[Access control and validation]
        Logic[Application logic and models]
        Crypto[Field encryption]
    end
    UsersDB[(users.db accounts and audit)]
    CasesDB[(cases.db support cases)]

    Browser -->|HTTP request| Routes
    Routes --> Access
    Access --> Logic
    Logic --> Crypto
    Logic --> UsersDB
    Crypto --> CasesDB
    Logic -->|HTML response| Browser
```

## 2. Components

| Component | File | Responsibility |
|-----------|------|----------------|
| Application factory | app/__init__.py | Builds the app, wires extensions, registers blueprints and security headers |
| Extensions | app/extensions.py | Shared database, login manager and cipher instances |
| Models | app/models.py | User, SupportCase and AuditLog data models |
| Forms | app/forms.py | Form definitions with validation and CSRF |
| Security | app/security.py | Role decorators and the audit helper |
| Encryption | app/crypto_utils.py | Encrypts and decrypts sensitive fields |
| Auth routes | app/routes/auth.py | Register, login, logout |
| Case routes | app/routes/cases.py | Case create, view, update, archive |
| Admin routes | app/routes/admin.py | User management and audit log |
| Main routes | app/routes/main.py | Landing page and dashboards |

## 3. Data model

```mermaid
classDiagram
    class User {
        int id
        string full_name
        string email
        string student_number
        string course
        string password_hash
        string role
        datetime created_at
    }
    class SupportCase {
        int id
        string reference
        int student_user_id
        string student_name
        string category
        string status
        text description_encrypted
        text staff_notes_encrypted
        int assigned_staff_id
        datetime submitted_at
        datetime last_updated_at
    }
    class AuditLog {
        int id
        datetime timestamp
        int actor_id
        string actor_email
        string action
        string detail
        string ip_address
    }
    User "1" --> "many" SupportCase : submits
    User "1" --> "many" AuditLog : generates
```

The User and AuditLog tables live in the accounts database. The SupportCase
table lives in the separate cases database. Because SQLite cannot enforce a
foreign key across two files, the link from a case back to its student is held
as an integer reference and checked in application code.

## 4. Data flow diagram

This shows how a student support request moves through the system.

```mermaid
flowchart LR
    Student((Student))
    Staff((Staff))
    P1[Submit request]
    P2[Validate and encrypt]
    P3[Store case]
    P4[View and manage case]
    CasesDB[(cases.db)]
    Audit[(audit log)]

    Student --> P1
    P1 --> P2
    P2 --> P3
    P3 --> CasesDB
    P3 --> Audit
    Staff --> P4
    P4 --> CasesDB
    P4 --> Audit
```

## 5. Trust boundaries

Three trust boundaries shape the design.

```mermaid
flowchart TD
    subgraph Untrusted[Untrusted zone]
        Browser[User browser]
    end
    subgraph AppZone[Application trust zone]
        Flask[Flask application and access control]
    end
    subgraph DataZone[Data trust zone]
        DBs[(Encrypted case store and accounts store)]
    end
    Browser -->|Boundary 1 validate and authenticate| Flask
    Flask -->|Boundary 2 encrypt sensitive fields| DBs
```

1. Browser to application. All input from the browser is untrusted and is
   validated and authenticated before it is acted on.
2. Application to data. Sensitive fields are encrypted before crossing into
   storage so the stored data is not readable on its own.
3. Between roles inside the application. Students, staff and admins are separated
   by the access control layer.

## 6. Secure design decisions

| Decision | Reason |
|----------|--------|
| Application factory pattern | Allows a separate, isolated app for testing |
| Role based access control in one module | Keeps the rules in one place and easy to audit |
| Default student role on registration | Enforces least privilege by design |
| Field level encryption rather than whole database | Protects the most sensitive fields while keeping the system simple to run |
| Separate databases for accounts and cases | Limits the blast radius if one store is exposed |
| Soft delete (archive) instead of hard delete | Preserves history for accountability |
| Audit log written in the same transaction as the action | Keeps the record consistent with what happened |
| Security headers on every response | Reduces common client side risks |

## 7. User interface design

The interface is deliberately plain and calm, since students may be reaching out
while under stress. Navigation changes based on role, so each user only sees the
actions available to them. Case status is shown with clear labels. Forms report
validation errors next to the field so mistakes are easy to correct.
