"""Application configuration.

Settings are read from environment variables where possible so that secrets
are kept out of the source code. A .env file is loaded at startup during
development. See .env.example for the variables that are expected.

The scenario asks for separate databases, so user accounts and support case
records are stored in two different SQLite files and wired up through
SQLAlchemy binds.
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")


class Config:
    # Secret key signs the session cookie. A random fallback is generated if
    # none is supplied, but a fixed value should always be set in production.
    SECRET_KEY = os.environ.get("SECRET_KEY") or os.urandom(32).hex()

    # Field level encryption key for sensitive case data. Generate one with
    # the helper in crypto_utils and store it in the environment.
    FIELD_ENCRYPTION_KEY = os.environ.get("FIELD_ENCRYPTION_KEY")

    # Main database holds user accounts and the audit log.
    SQLALCHEMY_DATABASE_URI = os.environ.get("USERS_DATABASE_URI") or (
        "sqlite:///" + os.path.join(INSTANCE_DIR, "users.db")
    )

    # Second database holds the support case records.
    SQLALCHEMY_BINDS = {
        "cases": os.environ.get("CASES_DATABASE_URI")
        or ("sqlite:///" + os.path.join(INSTANCE_DIR, "cases.db"))
    }

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session hardening.
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # Set to True when the app is served over HTTPS in deployment.
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"

    WTF_CSRF_TIME_LIMIT = None


class TestConfig(Config):
    """Configuration used by the test suite.

    Uses in memory databases and a fixed field encryption key so tests run
    without touching real data or requiring external setup.
    """

    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_BINDS = {"cases": "sqlite:///:memory:"}
    SECRET_KEY = "test-secret-key"
    # Fixed Fernet key for deterministic tests.
    FIELD_ENCRYPTION_KEY = "TfjWU4idEH-dMKV3h-4x5v13Y9jXs96Ig4f04qsAhCA="
