"""Web forms.

Using Flask-WTF gives two things at once. First, every form includes a CSRF
token that is checked on submission, which protects against cross site request
forgery. Second, the validators enforce input validation on the server side so
bad or oversized input is rejected before it reaches the database.
"""

from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SelectField,
    TextAreaField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    EqualTo,
    Optional,
    Regexp,
)

from app.models import SUPPORT_CATEGORIES, CASE_STATUSES, VALID_ROLES


class RegistrationForm(FlaskForm):
    full_name = StringField(
        "Full name", validators=[DataRequired(), Length(min=2, max=120)]
    )
    email = StringField(
        "Email", validators=[DataRequired(), Email(), Length(max=120)]
    )
    student_number = StringField(
        "Student number",
        validators=[
            Optional(),
            Length(max=32),
            Regexp(r"^[A-Za-z0-9\-]*$", message="Use letters, numbers or hyphens only."),
        ],
    )
    course = StringField("Course", validators=[Optional(), Length(max=120)])
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=10, message="Use at least 10 characters."),
        ],
    )
    confirm = PasswordField(
        "Confirm password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")


class SupportRequestForm(FlaskForm):
    category = SelectField(
        "Support category",
        choices=[(c, c) for c in SUPPORT_CATEGORIES],
        validators=[DataRequired()],
    )
    description = TextAreaField(
        "Describe your request",
        validators=[DataRequired(), Length(min=10, max=4000)],
    )
    submit = SubmitField("Submit request")


class CaseUpdateForm(FlaskForm):
    """Used by staff to progress a case."""

    status = SelectField(
        "Status",
        choices=[(s, s) for s in CASE_STATUSES],
        validators=[DataRequired()],
    )
    assigned_staff_id = SelectField(
        "Assigned staff", coerce=int, validators=[Optional()]
    )
    staff_notes = TextAreaField(
        "Internal staff notes", validators=[Optional(), Length(max=4000)]
    )
    submit = SubmitField("Save changes")


class UserRoleForm(FlaskForm):
    """Used by an administrator to change a user role."""

    role = SelectField(
        "Role",
        choices=[(r, r) for r in VALID_ROLES],
        validators=[DataRequired()],
    )
    submit = SubmitField("Update role")
