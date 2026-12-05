"""Administration routes.

Only administrators may reach these views. They cover user oversight, changing
a user role and reading the audit log. These are the actions that give system
oversight, which the scenario lists as an administrator responsibility.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from app.extensions import db
from app.forms import UserRoleForm
from app.models import User, AuditLog
from app.security import admin_required, record_action

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/users/<int:user_id>/role", methods=["GET", "POST"])
@login_required
@admin_required
def change_role(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)

    # An admin cannot change their own role, which prevents accidentally
    # removing the last administrator.
    if user.id == current_user.id:
        flash("You cannot change your own role.", "warning")
        return redirect(url_for("admin.users"))

    form = UserRoleForm()
    if form.validate_on_submit():
        old_role = user.role
        user.role = form.role.data
        record_action(
            "role_change",
            f"{user.email} changed from {old_role} to {user.role}",
        )
        db.session.commit()
        flash("User role updated.", "success")
        return redirect(url_for("admin.users"))

    form.role.data = user.role
    return render_template("admin/change_role.html", form=form, user=user)


@admin_bp.route("/audit")
@login_required
@admin_required
def audit():
    entries = (
        AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(200).all()
    )
    return render_template("admin/audit.html", entries=entries)
