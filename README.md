# Student Support Case Management System

A secure web application for a university Student Support Service. Students can
submit support requests about wellbeing, academic, financial, disability and
accommodation concerns, and staff can manage those cases securely. The project
was built for COM7033 Secure Software Development (Assessment 1).

## Purpose

The service previously relied on email and spreadsheets, which caused security
concerns, poor auditing and inconsistent case management. This application
replaces that approach with a role based system that keeps sensitive student
information protected and keeps a record of who did what.

## Roles

There are three roles:

- Student: submit support requests and view their own cases.
- Staff: view and manage all cases, assign cases, add internal notes and change
  case status.
- Admin: everything staff can do, plus manage users, change roles and read the
  audit log.

## Features

- Account registration and login with hashed passwords.
- Role based access control on every protected page.
- Create, view, update and archive (soft delete) support cases.
- Sensitive case fields (request description and internal staff notes) are
  encrypted before being stored.
- Separate databases for user accounts and case records.
- Audit log recording logins, case changes and denied access attempts.
- CSRF protection and server side input validation on all forms.
- Security headers applied to every response.

## Technology

- Python and Flask
- SQLite with SQLAlchemy (two databases through binds)
- Flask-Login for session management
- Flask-WTF and WTForms for forms, validation and CSRF protection
- cryptography (Fernet) for field level encryption
- pytest for unit tests

## Project structure

```
sec_soft_2/
  app/
    __init__.py        application factory
    extensions.py      shared extension instances
    models.py          User, SupportCase and AuditLog models
    forms.py           WTForms form definitions
    security.py        access control decorators and audit helper
    crypto_utils.py    field encryption helpers
    routes/            auth, cases, admin and main blueprints
    templates/         Jinja2 templates
    static/            stylesheet
  tests/               pytest unit tests
  config.py            configuration classes
  run.py               development entry point
  seed.py              creates demo accounts and a sample case
  requirements.txt     dependencies
```

## Setup

You need Python 3.11 or newer.

1. Create and activate a virtual environment.

   Windows PowerShell:
   ```
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

2. Install the dependencies.
   ```
   pip install -r requirements.txt
   ```

3. Create your environment file. Copy `.env.example` to `.env` and fill in the
   values. Generate the two keys with:
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
   Put the first value in `SECRET_KEY` and the second in
   `FIELD_ENCRYPTION_KEY`.

4. Optional: create demo accounts and a sample case.
   ```
   python seed.py
   ```

5. Run the application.
   ```
   python run.py
   ```
   Then open http://127.0.0.1:5000 in a browser.

## Demo accounts

These are created by `seed.py` and are for local testing only.

```
Admin:   admin@university.ac.uk   / AdminPass123
Staff:   staff@university.ac.uk   / StaffPass123
Student: student@university.ac.uk / StudentPass123
```

## Running the tests

```
pytest
```

The test suite covers password hashing, registration defaults, login,
encryption at rest, case CRUD, and role based access control.

## Security considerations

- Passwords are stored as salted PBKDF2 hashes, never in plain text.
- The request description and internal staff notes are encrypted at rest with
  Fernet, so direct access to the database file does not reveal them.
- Access control is enforced on the server for every protected view. A student
  cannot open another student's case, and only staff can see internal notes.
- New accounts are always created as students. Staff and admin roles can only be
  granted by an administrator.
- All forms include a CSRF token that is verified on submission.
- Input is validated on the server, including length limits and allowed values.
- The session cookie is HttpOnly and SameSite, with a 30 minute lifetime, and
  can be marked Secure for HTTPS deployments.
- An audit log records key actions to support accountability and non
  repudiation.

## Notes and limitations

- The built in Flask development server is for local use only. Use a production
  server such as waitress or gunicorn behind HTTPS for deployment.
- Rate limiting on login is not implemented and would be a sensible addition to
  reduce brute force risk.
- The field encryption key is symmetric and must be protected. In a production
  setting it would be held in a secrets manager rather than an environment file.
