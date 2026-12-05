"""Seed the databases with a few accounts and sample cases.

This makes it easy to try the app and to demonstrate the different roles. Run
it once after setting up the environment:

    python seed.py

The passwords here are for local demonstration only. Do not reuse them in a
real deployment.
"""

from app import create_app
from app.extensions import db
from app.models import User, SupportCase, ROLE_STUDENT, ROLE_STAFF, ROLE_ADMIN


def seed():
    app = create_app()
    with app.app_context():
        if User.query.first():
            print("Data already present. Skipping seed.")
            return

        admin = User(
            full_name="Alex Admin",
            email="admin@university.ac.uk",
            role=ROLE_ADMIN,
        )
        admin.set_password("AdminPass123")

        staff = User(
            full_name="Sam Support",
            email="staff@university.ac.uk",
            role=ROLE_STAFF,
        )
        staff.set_password("StaffPass123")

        student = User(
            full_name="Jordan Student",
            email="student@university.ac.uk",
            student_number="LTU-100245",
            course="BSc Computer Science",
            role=ROLE_STUDENT,
        )
        student.set_password("StudentPass123")

        db.session.add_all([admin, staff, student])
        db.session.commit()

        case = SupportCase(
            reference="SC-DEMO0001",
            student_user_id=student.id,
            student_name=student.full_name,
            course=student.course,
            category="Wellbeing",
            status="New",
        )
        case.description = "I would like to speak to someone about managing stress during exams."
        db.session.add(case)
        db.session.commit()

        print("Seed complete.")
        print("Admin:   admin@university.ac.uk / AdminPass123")
        print("Staff:   staff@university.ac.uk / StaffPass123")
        print("Student: student@university.ac.uk / StudentPass123")


if __name__ == "__main__":
    seed()
