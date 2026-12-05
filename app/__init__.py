"""Application factory.

Creating the app inside a function keeps configuration flexible and makes the
test suite able to build a fresh app with its own settings. The factory wires
up the database binds, login manager, field cipher, blueprints and a few
response security headers.
"""

import os

from flask import Flask, render_template

from config import Config, INSTANCE_DIR
from app.extensions import db, login_manager
from app import extensions
from app.crypto_utils import FieldCipher


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    # Make sure the folder for the SQLite files exists.
    os.makedirs(INSTANCE_DIR, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    # Set up the field cipher used by the models to encrypt sensitive data.
    extensions.cipher = FieldCipher(app.config.get("FIELD_ENCRYPTION_KEY"))

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register the feature blueprints.
    from app.routes.auth import auth_bp
    from app.routes.cases import cases_bp
    from app.routes.admin import admin_bp
    from app.routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(cases_bp)
    app.register_blueprint(admin_bp)

    register_error_handlers(app)
    register_security_headers(app)

    with app.app_context():
        db.create_all()

    return app


def register_error_handlers(app):
    @app.errorhandler(401)
    def unauthorized(error):
        return render_template("errors/401.html"), 401

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404


def register_security_headers(app):
    @app.after_request
    def set_headers(response):
        # A small set of headers that reduce common client side risks.
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'"
        )
        return response
