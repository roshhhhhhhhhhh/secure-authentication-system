# Secure Authentication System

A full-stack web application built with **Flask** that implements secure user authentication using **JWT tokens**, **bcrypt password hashing**, and **SQLAlchemy**. The project uses **SQLite** by default (no external database setup required) and features a modern, responsive UI built with **Bootstrap 5**.

---

## Features

- **User Registration** — Register with full name, email, and password. All inputs are validated, duplicate emails are blocked, and passwords are hashed with bcrypt before storage.
- **User Login** — Authenticate with email and password. A signed JWT token is issued on success and stored in the client session.
- **Protected Dashboard** — Only users with a valid JWT can access the dashboard, which displays their account details.
- **Logout** — Clears the JWT token from the client session, ending the authenticated session.
- **Security** — Passwords are never stored in plain text. Input validation, generic error messages (to prevent user enumeration), and secure session cookies are enforced throughout.

---



## Tech Stack


| Layer    | Technology                              |
| -------- | --------------------------------------- |
| Backend  | Python, Flask                           |
| Auth     | PyJWT, bcrypt                           |
| Database | SQLite (default), PostgreSQL (optional) |
| ORM      | Flask-SQLAlchemy                        |
| Frontend | HTML, CSS, Bootstrap 5                  |


---



## Project Structure

```
secure-authentication-system/
│
├── app.py                  # Flask application & routes
├── config.py               # Configuration settings
├── models.py               # SQLAlchemy User model
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── .gitignore
├── .env.example            # Environment variable template
│
├── templates/
│   ├── base.html           # Base layout with flash messages
│   ├── login.html          # Login page
│   ├── register.html       # Registration page
│   └── dashboard.html      # Protected dashboard
│
└── static/
    ├── css/
    │   └── style.css       # Custom styles
    └── images/
```

---



## Quick Start (No Configuration Required)

The app runs out of the box with SQLite — no database installation or `.env` file needed.

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)



### Run the application

```bash
# Clone and enter the project
git clone <repository-url>
cd secure-authentication-system

# Create and activate a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

Open your browser and navigate to: **[http://localhost:5000](http://localhost:5000)**

On first run, an `auth.db` SQLite file is created automatically in the project root.

---



## Database

This project uses **PostgreSQL** as the primary database for storing user account information securely.

PostgreSQL Setup

1. Install PostgreSQL

Download and install PostgreSQL from:

[https://www.postgresql.org/download/](https://www.postgresql.org/download/)

2. Create the Database

Open pgAdmin or PostgreSQL Query Tool and execute:

sql:

CREATE DATABASE auth_db;



3. Configure Environment Variables

Copy the `.env.example` file and rename it to `.env`.

Update the database connection string:

env:

DATABASE_URL=postgresql://postgres:[your_password@localhost:5432](mailto:your_password@localhost:5432)/auth_db

SECRET_KEY=your_secret_key

JWT_SECRET=your_jwt_secret

JWT_EXPIRATION_HOURS=24



Replace **your_password** with your PostgreSQL password.

4. Install Dependencies

Install all required Python packages:

```bash

pip install -r requirements.txt

```

If the PostgreSQL driver is not installed, run:

```bash

pip install psycopg2-binary

```

5. Run the Application

Start the Flask server:

```bash

python [app.py](http://app.py)

```

On the first run, SQLAlchemy automatically creates the required database tables.

The project uses SQLAlchemy ORM, allowing easy migration and database management while maintaining compatibility with PostgreSQL.

---



## Database Schema


| Column          | Type         | Description                |
| --------------- | ------------ | -------------------------- |
| id              | INTEGER (PK) | Auto-increment primary key |
| full_name       | VARCHAR(100) | User's full name           |
| email           | VARCHAR(120) | Unique email address       |
| hashed_password | VARCHAR(128) | bcrypt password hash       |
| created_at      | TIMESTAMP    | Account creation timestamp |


---



## Environment Variables

All variables are optional for local development. Sensible defaults are provided.


| Variable               | Description                       | Default                               |
| ---------------------- | --------------------------------- | ------------------------------------- |
| `SECRET_KEY`           | Flask session signing key         | `dev-secret-key-change-in-production` |
| `JWT_SECRET`           | Secret key for signing JWT tokens | `jwt-secret-key-change-in-production` |
| `JWT_EXPIRATION_HOURS` | JWT token lifetime in hours       | `24`                                  |
| `DATABASE_URL`         | Database connection string        | SQLite (`auth.db` in project root)    |


---



## Usage

1. **Register** — Go to `/register`, fill in your full name, email, and password, then submit.
2. **Login** — Go to `/login`, enter your email and password. On success, a JWT is stored in your session.
3. **Dashboard** — After login, you are redirected to `/dashboard` where your account details are displayed.
4. **Logout** — Click the **Logout** button to clear your JWT token and end the session.

---



## Security Highlights

- Passwords are hashed with **bcrypt** (never stored in plain text).
- Authentication uses **JWT** tokens signed with HS256.
- JWT tokens are stored in Flask's **signed session cookie** (client session).
- Login errors use a **generic message** ("Invalid email or password") to prevent user enumeration.
- All form inputs are **validated** on the server side.
- Session cookies are set with `HttpOnly` and `SameSite=Lax` flags.

---



## Screenshots

> Add screenshots of your running application here after deployment.


| Page      | Description                         |
| --------- | ----------------------------------- |
| Login     | Modern login form with gradient UI  |
| Register  | Registration form with validation   |
| Dashboard | Protected page showing user details |


---



## License

This project was built as an internship assignment. Feel free to use and modify it for learning purposes.