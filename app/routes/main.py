"""General pages: landing page and the role aware dashboard."""

from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

from app.models import SupportCase

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    # Students see a summary of their own cases. Staff and admins see counts
    # across all cases so they can judge workload at a glance.
    if current_user.is_staff:
        total = SupportCase.query.count()
        open_cases = SupportCase.query.filter(
            SupportCase.status != "Closed"
        ).count()
        assigned = SupportCase.query.filter_by(
            assigned_staff_id=current_user.id
        ).count()
        return render_template(
            "dashboard_staff.html",
            total=total,
            open_cases=open_cases,
            assigned=assigned,
        )

    my_cases = (
        SupportCase.query.filter_by(student_user_id=current_user.id)
        .order_by(SupportCase.submitted_at.desc())
        .all()
    )
    return render_template("dashboard_student.html", cases=my_cases)
