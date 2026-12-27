"""
Application configuration for the Secure Authentication System.
"""

import os
import secrets

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DEFAULT_SQLITE_PATH = os.path.join(BASE_DIR, "auth.db")
APP_ENV = os.environ.get("APP_ENV", "development").strip().lower()
IS_PRODUCTION = APP_ENV == "production"

SECRET_KEY = os.environ.get("SECRET_KEY")
JWT_SECRET = os.environ.get("JWT_SECRET")

if IS_PRODUCTION and (not SECRET_KEY or not JWT_SECRET):
    raise RuntimeError("SECRET_KEY and JWT_SECRET must be set in production.")


class Config:
    """Base configuration for the application."""

    SECRET_KEY = SECRET_KEY or secrets.token_urlsafe(32)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{DEFAULT_SQLITE_PATH.replace(os.sep, '/')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET = JWT_SECRET or secrets.token_urlsafe(32)
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRATION_HOURS = int(os.environ.get("JWT_EXPIRATION_HOURS", "24"))

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = IS_PRODUCTION
