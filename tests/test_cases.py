"""Tests for case creation, encryption at rest and CRUD behaviour."""

from app.extensions import db
from app.models import SupportCase
from tests.conftest import login


def create_case_as(client, category="Wellbeing", description="I need some help with exam stress please."):
    return client.post(
        "/cases/new",
        data={"category": category, "description": description},
        follow_redirects=True,
    )


def test_student_can_create_case(client, student):
    login(client, "student@test.ac.uk", "StudentPass123")
    response = create_case_as(client)
    assert response.status_code == 200
    assert SupportCase.query.count() == 1


def test_description_is_encrypted_at_rest(client, student):
    login(client, "student@test.ac.uk", "StudentPass123")
    secret = "This is a private wellbeing message."
    create_case_as(client, description=secret)

    case = SupportCase.query.first()
    # The raw stored column must not contain the plain text.
    assert case._description != secret
    assert secret not in case._description
    # The property decrypts it back to the original value.
    assert case.description == secret


def test_staff_can_update_status_and_notes(client, student, staff):
    login(client, "student@test.ac.uk", "StudentPass123")
    create_case_as(client)
    case = SupportCase.query.first()
    client.get("/logout")

    login(client, "staff@test.ac.uk", "StaffPass123")
    client.post(
        f"/cases/{case.id}/update",
        data={
            "status": "In Progress",
            "assigned_staff_id": 0,
            "staff_notes": "Booked a counselling session.",
        },
        follow_redirects=True,
    )
    refreshed = db.session.get(SupportCase, case.id)
    assert refreshed.status == "In Progress"
    assert refreshed.staff_notes == "Booked a counselling session."


def test_archive_closes_case_without_deleting(client, student, staff):
    login(client, "student@test.ac.uk", "StudentPass123")
    create_case_as(client)
    case = SupportCase.query.first()
    client.get("/logout")

    login(client, "staff@test.ac.uk", "StaffPass123")
    client.post(f"/cases/{case.id}/archive", follow_redirects=True)
    refreshed = db.session.get(SupportCase, case.id)
    # The record still exists but is marked Closed.
    assert refreshed is not None
    assert refreshed.status == "Closed"
