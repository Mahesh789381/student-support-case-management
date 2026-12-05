"""Authentication routes: register, login and logout.

New accounts are always created with the student role. Staff and admin roles
can only be granted by an administrator through the admin area, which prevents a
user from signing up with elevated access.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app.extensions import db
from app.forms import RegistrationForm, LoginForm
from app.models import User, ROLE_STUDENT
from app.security import record_action

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = RegistrationForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("An account with that email already exists.", "danger")
            return render_template("auth/register.html", form=form)

        user = User(
            full_name=form.full_name.data.strip(),
            email=email,
            student_number=(form.student_number.data or "").strip() or None,
            course=(form.course.data or "").strip() or None,
            role=ROLE_STUDENT,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        record_action("register", f"New account {email}")
        db.session.commit()

        flash("Account created. You can now sign in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()

        # The same message is shown whether the email or the password was
        # wrong so an attacker cannot tell which accounts exist.
        if user is None or not user.check_password(form.password.data):
            record_action("login_failed", f"Failed sign in for {email}")
            db.session.commit()
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", form=form)

        login_user(user)
        record_action("login", f"{email} signed in")
        db.session.commit()
        flash("Signed in successfully.", "success")

        # Only redirect to a local next target to avoid open redirects.
        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)
        return redirect(url_for("main.dashboard"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    record_action("logout", f"{current_user.email} signed out")
    db.session.commit()
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("auth.login"))
