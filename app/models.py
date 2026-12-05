"""Database models.

There are three roles in the system:

  student - can submit support requests and view their own cases.
  staff   - can view and manage cases, add internal notes, change status.
  admin   - can manage users and has full oversight of the system.

User accounts and the audit log live in the default database. Support cases
live in the separate cases database through the "cases" bind. Sensitive case
fields are encrypted at rest using the field cipher set up in the factory.
"""

from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import extensions
from app.extensions import db


ROLE_STUDENT = "student"
ROLE_STAFF = "staff"
ROLE_ADMIN = "admin"
VALID_ROLES = (ROLE_STUDENT, ROLE_STAFF, ROLE_ADMIN)

SUPPORT_CATEGORIES = (
    "Academic",
    "Financial",
    "Wellbeing",
    "Disability",
    "Accommodation",
    "Other",
)

CASE_STATUSES = (
    "New",
    "In Progress",
    "Awaiting Student",
    "Closed",
)


def now_utc():
    """Current time as a timezone aware UTC value."""
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    student_number = db.Column(db.String(32), unique=True, nullable=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    course = db.Column(db.String(120), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_STUDENT)
    created_at = db.Column(db.DateTime, default=now_utc)

    def set_password(self, password):
        # Werkzeug uses a salted PBKDF2 hash by default, so plain passwords are
        # never stored.
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_staff(self):
        return self.role in (ROLE_STAFF, ROLE_ADMIN)

    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class SupportCase(db.Model):
    __tablename__ = "support_cases"
    __bind_key__ = "cases"

    id = db.Column(db.Integer, primary_key=True)
    reference = db.Column(db.String(32), unique=True, nullable=False, index=True)

    # Links back to the User id in the other database. SQLite binds cannot share
    # a foreign key across files, so this is a plain integer reference and the
    # relationship is enforced in application code.
    student_user_id = db.Column(db.Integer, nullable=False, index=True)
    student_name = db.Column(db.String(120), nullable=False)
    course = db.Column(db.String(120), nullable=True)

    category = db.Column(db.String(40), nullable=False)
    status = db.Column(db.String(40), nullable=False, default="New")

    # Encrypted at rest. The columns hold Fernet tokens, not plain text.
    _description = db.Column("description", db.Text, nullable=False)
    _staff_notes = db.Column("staff_notes", db.Text, nullable=True)

    assigned_staff_id = db.Column(db.Integer, nullable=True, index=True)

    submitted_at = db.Column(db.DateTime, default=now_utc)
    last_updated_at = db.Column(db.DateTime, default=now_utc, onupdate=now_utc)

    # Description getters and setters handle encryption transparently so the
    # rest of the code works with plain strings.
    @property
    def description(self):
        return extensions.cipher.decrypt(self._description)

    @description.setter
    def description(self, value):
        self._description = extensions.cipher.encrypt(value)

    @property
    def staff_notes(self):
        if self._staff_notes is None:
            return ""
        return extensions.cipher.decrypt(self._staff_notes)

    @staff_notes.setter
    def staff_notes(self, value):
        if value is None or value == "":
            self._staff_notes = None
        else:
            self._staff_notes = extensions.cipher.encrypt(value)

    def __repr__(self):
        return f"<SupportCase {self.reference} ({self.status})>"


class AuditLog(db.Model):
    """Append only record of important actions for accountability.

    Storing who did what and when supports non repudiation and helps with the
    auditing problems described in the scenario.
    """

    __tablename__ = "audit_log"

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=now_utc, index=True)
    actor_id = db.Column(db.Integer, nullable=True)
    actor_email = db.Column(db.String(120), nullable=True)
    action = db.Column(db.String(80), nullable=False)
    detail = db.Column(db.String(255), nullable=True)
    ip_address = db.Column(db.String(64), nullable=True)

    def __repr__(self):
        return f"<AuditLog {self.action} by {self.actor_email}>"
