# Secure Authentication System

A Flask web application demonstrating account registration, password hashing, JWT-based login sessions, and a protected dashboard. The interface uses server-rendered Jinja templates, Bootstrap, and custom CSS.

## Features

- User registration with server-side name, email, and password validation.
- Password hashing and verification with bcrypt.
- JWT creation and validation using HS256.
- JWT stored inside Flask's signed, HTTP-only session cookie.
- Protected dashboard requiring a valid session JWT.
- Generic login failure messages and duplicate-email handling.
- CSRF protection for form submissions, including logout.
- SQLite by default, with PostgreSQL supported through SQLAlchemy.

## Technology

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask |
| Authentication | PyJWT, bcrypt |
| Database | SQLite by default; PostgreSQL supported |
| ORM | Flask-SQLAlchemy |
| Form security | Flask-WTF CSRF protection |
| Frontend | Jinja, HTML, CSS, Bootstrap 5 |

## Project structure

```text
.
├── app.py
├── config.py
├── models.py
├── requirements.txt
├── .env.example
├── .gitignore
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── login.html
│   └── register.html
└── static/
    └── css/
        └── style.css
```

## Local setup

Requirements: Python 3.10+ and pip.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Open http://127.0.0.1:5000. SQLite is used by default and the `auth.db` database file is created automatically when the application starts.

## Configuration

The application loads `.env` values through python-dotenv. See `.env.example` for the available settings.

| Variable | Purpose |
| --- | --- |
| `APP_ENV` | Set to `production` to enable production configuration checks |
| `SECRET_KEY` | Flask session signing key |
| `JWT_SECRET` | JWT signing key |
| `JWT_EXPIRATION_HOURS` | JWT lifetime; defaults to 24 |
| `DATABASE_URL` | SQLAlchemy connection URL; defaults to local SQLite |
| `FLASK_DEBUG` | Enable Flask debug mode only for local development |
| `FLASK_HOST` | Bind address; defaults to `127.0.0.1` |
| `PORT` | Port; defaults to `5000` |

For production, set `APP_ENV=production` and provide strong, independently generated `SECRET_KEY` and `JWT_SECRET` values. The application refuses to start in production mode if either is missing. Use HTTPS and configure the deployment platform and reverse proxy appropriately.

### PostgreSQL (optional)

Install the PostgreSQL driver (already listed in `requirements.txt`) and set a SQLAlchemy URL, for example:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/auth_db
```

Create the database before starting the application. Do not commit real credentials to `.env.example` or source control.

## Authentication flow

1. Register with a name, email, password, and confirmation.
2. The server validates the input and stores a bcrypt password hash.
3. Log in with the registered email and password.
4. On successful login, the server creates a signed JWT and stores it in the Flask session.
5. The dashboard validates the JWT before displaying account details.
6. Logout is a CSRF-protected POST request that clears the session token.

## Security scope

This is an educational authentication project, not a complete production identity service. It includes bcrypt password hashing, signed JWTs, HTTP-only and SameSite session cookies, and CSRF protection for form posts. Before public production use, add and test controls such as login rate limiting, password reset and email verification, account lockout policy, security monitoring, deployment-specific HTTPS configuration, and automated security tests. Keep dependencies updated and never enable Flask debug mode in production.

## Build and test

No automated test suite is currently included in this repository. At minimum, verify registration, duplicate registration, valid and invalid login, protected dashboard access, logout, expired/invalid JWT handling, CSRF rejection, and both SQLite and PostgreSQL configurations before deployment.

## License

This project was built as an internship assignment and is intended for learning and demonstration.
