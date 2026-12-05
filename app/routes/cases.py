"""Support case routes.

This blueprint holds the main CRUD operations:

  create  - a student submits a new support request.
  read    - students read their own cases, staff read any case.
  update  - staff change status, assign a case and add internal notes.
  archive - staff close a case (a soft delete that keeps the record).

Access is checked on every view. A student can never open another student's
case, and only staff can see internal notes or change case state.
"""

import secrets
from datetime import datetime, timezone

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    abort,
    request,
)
from flask_login import login_required, current_user

from app.extensions import db
from app.forms import SupportRequestForm, CaseUpdateForm
from app.models import SupportCase, User, ROLE_STAFF, ROLE_ADMIN
from app.security import staff_required, record_action

cases_bp = Blueprint("cases", __name__, url_prefix="/cases")


def generate_reference():
    """Create a short unique case reference such as SC-1A2B3C4D."""
    while True:
        candidate = "SC-" + secrets.token_hex(4).upper()
        if not SupportCase.query.filter_by(reference=candidate).first():
            return candidate


def can_view_case(case):
    """A case is viewable by its owner or by any staff member."""
    if current_user.is_staff:
        return True
    return case.student_user_id == current_user.id


@cases_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_case():
    form = SupportRequestForm()
    if form.validate_on_submit():
        case = SupportCase(
            reference=generate_reference(),
            student_user_id=current_user.id,
            student_name=current_user.full_name,
            course=current_user.course,
            category=form.category.data,
            status="New",
        )
        case.description = form.description.data.strip()
        db.session.add(case)
        record_action("case_create", f"Created case {case.reference}")
        db.session.commit()
        flash(f"Request submitted. Your reference is {case.reference}.", "success")
        return redirect(url_for("cases.view_case", case_id=case.id))

    return render_template("cases/new.html", form=form)


@cases_bp.route("/<int:case_id>")
@login_required
def view_case(case_id):
    case = db.session.get(SupportCase, case_id)
    if case is None:
        abort(404)
    if not can_view_case(case):
        record_action("access_denied", f"Tried to view case {case_id}")
        db.session.commit()
        abort(403)

    assigned_staff = None
    if case.assigned_staff_id:
        assigned_staff = db.session.get(User, case.assigned_staff_id)

    return render_template(
        "cases/view.html", case=case, assigned_staff=assigned_staff
    )


@cases_bp.route("/all")
@login_required
@staff_required
def all_cases():
    # Optional filtering by status and category for staff.
    status = request.args.get("status")
    category = request.args.get("category")
    query = SupportCase.query
    if status:
        query = query.filter_by(status=status)
    if category:
        query = query.filter_by(category=category)
    cases = query.order_by(SupportCase.last_updated_at.desc()).all()
    return render_template("cases/all.html", cases=cases)


@cases_bp.route("/<int:case_id>/update", methods=["GET", "POST"])
@login_required
@staff_required
def update_case(case_id):
    case = db.session.get(SupportCase, case_id)
    if case is None:
        abort(404)

    form = CaseUpdateForm()
    # Populate the assignable staff list from current staff and admins.
    staff_members = User.query.filter(
        User.role.in_((ROLE_STAFF, ROLE_ADMIN))
    ).all()
    form.assigned_staff_id.choices = [(0, "Unassigned")] + [
        (s.id, s.full_name) for s in staff_members
    ]

    if form.validate_on_submit():
        case.status = form.status.data
        chosen = form.assigned_staff_id.data
        case.assigned_staff_id = chosen if chosen and chosen != 0 else None
        case.staff_notes = form.staff_notes.data or ""
        case.last_updated_at = datetime.now(timezone.utc)
        record_action("case_update", f"Updated case {case.reference}")
        db.session.commit()
        flash("Case updated.", "success")
        return redirect(url_for("cases.view_case", case_id=case.id))

    if request.method == "GET":
        form.status.data = case.status
        form.assigned_staff_id.data = case.assigned_staff_id or 0
        form.staff_notes.data = case.staff_notes

    return render_template("cases/update.html", form=form, case=case)


@cases_bp.route("/<int:case_id>/archive", methods=["POST"])
@login_required
@staff_required
def archive_case(case_id):
    # Archiving sets the status to Closed rather than deleting the record so
    # the history is kept for auditing and accountability.
    case = db.session.get(SupportCase, case_id)
    if case is None:
        abort(404)
    case.status = "Closed"
    case.last_updated_at = datetime.now(timezone.utc)
    record_action("case_archive", f"Archived case {case.reference}")
    db.session.commit()
    flash("Case closed and archived.", "info")
    return redirect(url_for("cases.view_case", case_id=case.id))
