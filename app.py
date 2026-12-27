
import os
import re
from datetime import datetime, timedelta, timezone
from functools import wraps

import bcrypt
import jwt
from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from sqlalchemy.exc import IntegrityError
from flask_wtf.csrf import CSRFProtect

from config import Config
from models import User, db

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
CSRFProtect(app)


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
MIN_PASSWORD_LENGTH = 8
MAX_FULL_NAME_LENGTH = 100


def validate_full_name(full_name: str) -> str | None:
    """Return an error message if full name is invalid, else None."""
    full_name = full_name.strip()
    if not full_name:
        return "Full name is required."
    if len(full_name) < 2:
        return "Full name must be at least 2 characters."
    if len(full_name) > MAX_FULL_NAME_LENGTH:
        return f"Full name must not exceed {MAX_FULL_NAME_LENGTH} characters."
    return None


def validate_email(email: str) -> str | None:
    """Return an error message if email is invalid, else None."""
    email = email.strip().lower()
    if not email:
        return "Email is required."
    if not EMAIL_PATTERN.match(email):
        return "Please enter a valid email address."
    return None


def validate_password(password: str) -> str | None:
    """Return an error message if password is invalid, else None."""
    if not password:
        return "Password is required."
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must contain at least one letter and one number."
    return None


# ---------------------------------------------------------------------------
# Password hashing (bcrypt)
# ---------------------------------------------------------------------------


def hash_password(plain_password: str) -> str:
    """Hash a plain-text password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def check_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against a bcrypt hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


# ---------------------------------------------------------------------------
# JWT helpers
# ---------------------------------------------------------------------------


def create_jwt_token(user_id: int, email: str) -> str:
    """Generate a signed JWT for the authenticated user."""
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": datetime.now(timezone.utc)
        + timedelta(hours=app.config["JWT_EXPIRATION_HOURS"]),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(
        payload,
        app.config["JWT_SECRET"],
        algorithm=app.config["JWT_ALGORITHM"],
    )


def decode_jwt_token(token: str) -> dict | None:
    """Decode and validate a JWT. Returns payload or None if invalid/expired."""
    try:
        return jwt.decode(
            token,
            app.config["JWT_SECRET"],
            algorithms=[app.config["JWT_ALGORITHM"]],
        )
    except jwt.PyJWTError:
        return None


def get_current_user() -> User | None:
    """Return the logged-in user from the session JWT, or None."""
    token = session.get("token")
    if not token:
        return None

    payload = decode_jwt_token(token)
    if not payload:
        session.pop("token", None)
        return None

    return db.session.get(User, payload["user_id"])


def jwt_required(f):
    """Decorator: restrict route access to users with a valid JWT in session."""

    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(user, *args, **kwargs)

    return decorated


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.route("/")
def index():
    """Redirect to dashboard if logged in, otherwise to login."""
    if get_current_user():
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register a new user with validated inputs and bcrypt-hashed password."""
    if get_current_user():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validate all inputs
        errors = []
        for validator, value in [
            (validate_full_name, full_name),
            (validate_email, email),
            (validate_password, password),
        ]:
            error = validator(value)
            if error:
                errors.append(error)

        if password != confirm_password:
            errors.append("Passwords do not match.")

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "register.html",
                full_name=full_name,
                email=email.strip().lower(),
            )

        # Create user with hashed password
        new_user = User(
            full_name=full_name.strip(),
            email=email.strip().lower(),
            hashed_password=hash_password(password),
        )

        try:
            db.session.add(new_user)
            db.session.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
        except IntegrityError:
            db.session.rollback()
            flash("An account with this email already exists.", "danger")
            return render_template(
                "register.html",
                full_name=full_name,
                email=email.strip().lower(),
            )

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate user and issue a JWT stored in the client session."""
    if get_current_user():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        email_error = validate_email(email)
        if email_error:
            flash(email_error, "danger")
            return render_template("login.html", email=email.strip().lower())

        if not password:
            flash("Password is required.", "danger")
            return render_template("login.html", email=email.strip().lower())

        user = User.query.filter_by(email=email.strip().lower()).first()

        # Generic error message to prevent user enumeration
        if not user or not check_password(password, user.hashed_password):
            flash("Invalid email or password.", "danger")
            return render_template("login.html", email=email.strip().lower())

        # Generate JWT and store in client session
        token = create_jwt_token(user.id, user.email)
        session["token"] = token
        flash(f"Welcome back, {user.full_name}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/dashboard")
@jwt_required
def dashboard(user):
    """Protected page — only accessible with a valid JWT token."""
    return render_template("dashboard.html", user=user)


@app.route("/logout", methods=["POST"])
def logout():
    """Remove JWT token from client session to log the user out."""
    session.pop("token", None)
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------


@app.errorhandler(404)
def not_found(error):
    flash("Page not found.", "warning")
    return redirect(url_for("index"))


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    flash("An unexpected error occurred. Please try again.", "danger")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Application entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(
        debug=os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true", "yes"},
        host=os.environ.get("FLASK_HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
    )
