"""Tests for registration, login and password handling."""

from app.models import User, ROLE_STUDENT
from tests.conftest import login


def test_password_is_hashed_not_plain(app, student):
    # The stored hash must never equal the plain password.
    user = User.query.filter_by(email="student@test.ac.uk").first()
    assert user.password_hash != "StudentPass123"
    assert user.check_password("StudentPass123")
    assert not user.check_password("WrongPassword")


def test_registration_creates_student_account(client, app):
    response = client.post(
        "/register",
        data={
            "full_name": "New Person",
            "email": "new@test.ac.uk",
            "student_number": "LTU-55",
            "course": "BSc Testing",
            "password": "LongEnoughPass1",
            "confirm": "LongEnoughPass1",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    user = User.query.filter_by(email="new@test.ac.uk").first()
    assert user is not None
    # New sign ups must only ever be students, never staff or admin.
    assert user.role == ROLE_STUDENT


def test_login_with_valid_credentials(client, student):
    response = login(client, "student@test.ac.uk", "StudentPass123")
    assert b"Signed in successfully" in response.data


def test_login_with_invalid_credentials(client, student):
    response = login(client, "student@test.ac.uk", "nope")
    assert b"Invalid email or password" in response.data
