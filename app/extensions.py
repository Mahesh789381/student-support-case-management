"""Shared extension instances.

These are created here without an app so they can be imported anywhere and
then bound to the application inside the factory. This avoids circular imports
between the models and the application module.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

# Where anonymous users are sent when they try to reach a protected page.
login_manager.login_view = "auth.login"
login_manager.login_message = "Please sign in to continue."
login_manager.login_message_category = "warning"

# Set at startup in the factory so models can encrypt and decrypt fields.
cipher = None
