# Job Portal — Auth Backend

FastAPI + PostgreSQL backend for user registration and login. Built as the
authentication foundation for a job portal: users register, log in to get a JWT,
and use that token to access protected routes.

## Features

- `POST /register` — register with `email` + `password` (+ optional `full_name`),
  password hashed with **passlib (bcrypt)**, returns the new user **without** the password.
- `POST /login` — verifies credentials and returns a **JWT** access token (**python-jose**).
- `GET /me` — protected route; returns the logged-in user's profile from the token.
- `GET /health` — simple liveness check.

## Project structure

```
app/
├── main.py            # FastAPI app, startup table creation, router wiring
├── database.py        # SQLAlchemy engine, session, get_db dependency
├── models.py          # User ORM model (users table)
├── schemas.py         # Pydantic request/response models
├── dependencies.py    # get_current_user (JWT auth dependency)
├── core/
│   ├── config.py      # Settings loaded from .env
│   └── security.py    # password hashing + JWT encode/decode
└── routers/
    └── auth.py        # /register, /login, /me
```

## Setup

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1      # Windows PowerShell
   # source .venv/bin/activate       # macOS/Linux
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Configure environment. Copy `.env.example` to `.env` and edit:

   ```powershell
   copy .env.example .env
   ```

   Generate a strong secret key:

   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Make sure `DATABASE_URL` points at a running PostgreSQL database, e.g.:

   ```
   DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/job_portal
   ```

   Create the database first if it doesn't exist:

   ```sql
   CREATE DATABASE job_portal;
   ```

   (Tables are created automatically on app startup.)

4. Run the server:

   ```powershell
   uvicorn app.main:app --reload
   ```

   Open interactive docs at http://127.0.0.1:8000/docs

## Example usage

```bash
# Register
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"email":"jane@example.com","password":"supersecret","full_name":"Jane Doe"}'

# Login -> { "access_token": "...", "token_type": "bearer" }
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"jane@example.com","password":"supersecret"}'

# Me (use the token from login)
curl http://127.0.0.1:8000/me \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

## How the constraints are handled

| Constraint | Behaviour |
|---|---|
| Email already registered | Returns **400** `"Email is already registered."` Enforced by a pre-check *and* a DB unique constraint (handles the race condition / double-submit). |
| Never store/return plain-text passwords | Password is bcrypt-hashed before saving; the `UserOut` response schema has no password field at all. |
| DB is down during register/login | DB errors are caught and return **503** `"Service temporarily unavailable..."` instead of a 500 with a stack trace. `pool_pre_ping` detects dead connections. |
| `/me` with no token | Returns **401 Unauthorized** (`HTTPBearer(auto_error=False)` + explicit 401). |
| Invalid credentials on login | Returns **401** with a generic message (doesn't reveal whether the email exists). |
```
