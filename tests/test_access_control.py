"""Tests for role based access control and the audit log.

These checks confirm that students cannot reach staff or admin areas and that
one student cannot view another student's case.
"""

from app.extensions import db
from app.models import SupportCase, AuditLog, User, ROLE_STUDENT
from tests.conftest import login, make_user


def test_student_cannot_reach_all_cases(client, student):
    login(client, "student@test.ac.uk", "StudentPass123")
    response = client.get("/cases/all")
    assert response.status_code == 403


def test_student_cannot_reach_admin_users(client, student):
    login(client, "student@test.ac.uk", "StudentPass123")
    response = client.get("/admin/users")
    assert response.status_code == 403


def test_student_cannot_view_other_students_case(client, student):
    # First student creates a case.
    login(client, "student@test.ac.uk", "StudentPass123")
    client.post(
        "/cases/new",
        data={"category": "Academic", "description": "Help with my dissertation structure."},
        follow_redirects=True,
    )
    case = SupportCase.query.first()
    client.get("/logout")

    # A second student must not be able to open it.
    make_user("other@test.ac.uk", "OtherPass123", ROLE_STUDENT, "Other Student")
    login(client, "other@test.ac.uk", "OtherPass123")
    response = client.get(f"/cases/{case.id}")
    assert response.status_code == 403


def test_anonymous_redirected_to_login(client, app):
    response = client.get("/dashboard", follow_redirects=True)
    assert b"Please sign in" in response.data or b"Sign in" in response.data


def test_denied_access_is_audited(client, student):
    login(client, "student@test.ac.uk", "StudentPass123")
    client.get("/admin/users")
    entry = AuditLog.query.filter_by(action="access_denied").first()
    assert entry is not None
    assert entry.actor_email == "student@test.ac.uk"
