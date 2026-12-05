"""Access control decorators and the audit helper.

Role based access control is enforced here so the rules sit in one place. Each
protected view declares which roles may use it. Attempts to reach a view
without the right role are refused with a 403 and recorded in the audit log.
"""

from functools import wraps

from flask import abort, request
from flask_login import current_user

from app.extensions import db
from app.models import AuditLog, ROLE_STAFF, ROLE_ADMIN


def record_action(action, detail=None):
    """Write an entry to the audit log.

    Kept deliberately small so it can be called from any view. The caller is
    responsible for committing, which usually happens as part of the main
    operation so the action and its log entry are saved together.
    """
    actor_id = getattr(current_user, "id", None) if current_user else None
    actor_email = getattr(current_user, "email", None) if current_user else None
    entry = AuditLog(
        actor_id=actor_id,
        actor_email=actor_email,
        action=action,
        detail=detail,
        ip_address=request.remote_addr if request else None,
    )
    db.session.add(entry)
    return entry


def roles_required(*roles):
    """Allow the view only for users whose role is in the given list."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.role not in roles:
                record_action(
                    "access_denied",
                    f"Blocked from {request.path} with role {current_user.role}",
                )
                db.session.commit()
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator


def staff_required(view):
    return roles_required(ROLE_STAFF, ROLE_ADMIN)(view)


def admin_required(view):
    return roles_required(ROLE_ADMIN)(view)
