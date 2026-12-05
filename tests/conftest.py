"""Shared test fixtures.

A fresh application and database are built for each test so tests do not affect
one another. Helper functions create users of each role and sign them in.
"""

import pytest

from app import create_app
from app.extensions import db
from app.models import User, ROLE_STUDENT, ROLE_STAFF, ROLE_ADMIN
from config import TestConfig


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def make_user(email, password, role=ROLE_STUDENT, full_name="Test User"):
    user = User(full_name=full_name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def student(app):
    return make_user("student@test.ac.uk", "StudentPass123", ROLE_STUDENT, "Student One")


@pytest.fixture
def staff(app):
    return make_user("staff@test.ac.uk", "StaffPass123", ROLE_STAFF, "Staff One")


@pytest.fixture
def admin(app):
    return make_user("admin@test.ac.uk", "AdminPass123", ROLE_ADMIN, "Admin One")


def login(client, email, password):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )
