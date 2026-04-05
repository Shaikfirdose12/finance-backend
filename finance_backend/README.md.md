# Finance Dashboard Backend

A role-based REST API backend for managing financial records, built with FastAPI, SQLAlchemy, and SQLite. Different users get different levels of access depending on their role — viewers can only read, analysts can read and access insights, and admins have full control.

---

## Tech Stack

- **Python 3.11**
- **FastAPI** — web framework
- **SQLAlchemy** — ORM and database access
- **SQLite** — database (file-based, no setup needed)
- **Pydantic v2** — request validation and settings
- **python-jose** — JWT token generation and verification
- **passlib + bcrypt** — password hashing
- **Uvicorn** — ASGI server

---

## Project Structure

```
finance_backend/
│
├── main.py                  # App entry point, router registration, startup
├── config.py                # Environment settings via pydantic-settings
├── requirements.txt         # All dependencies
├── .env.example             # Environment variable template
├── README.md
│
└── app/
    ├── models/
    │   ├── user.py          # User model with Role enum (viewer, analyst, admin)
    │   └── transaction.py   # Transaction model (amount, type, category, date)
    │
    ├── routers/
    │   ├── auth.py          # POST /auth/login
    │   ├── users.py         # CRUD for users (admin only)
    │   ├── transactions.py  # CRUD for financial records
    │   └── dashboard.py     # Summary and analytics endpoints
    │
    ├── services/
    │   ├── auth_service.py          # Login logic
    │   ├── user_service.py          # User creation, role updates, deactivation
    │   ├── transaction_service.py   # Transaction CRUD and filtering
    │   └── dashboard_service.py     # Aggregations and trend calculations
    │
    ├── core/
    │   ├── security.py      # Password hashing and JWT creation/decoding
    │   ├── dependencies.py  # get_current_user, require_roles() guard
    │   └── errors.py        # Global validation error handler
    │
    ├── db/
    │   ├── session.py       # SQLAlchemy engine, SessionLocal, Base, get_db
    │   └── init_db.py       # Creates all tables on startup
    │
    └── middleware/
        └── rbac.py          # Audit logging middleware (logs every request)
```

---

## Setup and Installation

### Requirements

- Python 3.10 or above (3.11 recommended)
- pip

### Step 1 — Clone or create the project folder

```bash
mkdir finance_backend
cd finance_backend
```

### Step 2 — Create a virtual environment

```bash
python -m venv venv
```

### Step 3 — Activate the virtual environment

**Windows:**
```bash
venv\Scripts\activate.bat
```

**Mac / Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` appear at the start of your terminal line.

### Step 4 — Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 5 — Set up your environment file

```bash
copy .env.example .env        # Windows
cp .env.example .env          # Mac/Linux
```

Open `.env` and set a strong `SECRET_KEY`:

```
SECRET_KEY=your-long-random-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
DATABASE_URL=sqlite:///./finance.db
```

### Step 6 — Create your first admin user

Open a Python shell inside the project folder:

```bash
python
```

Then run:

```python
from app.db.session import SessionLocal
from app.services.user_service import create_user
from app.models.user import Role

db = SessionLocal()
create_user(db, "Admin User", "admin@example.com", "admin123", Role.admin)
exit()
```

### Step 7 — Start the server

```bash
uvicorn main:app --reload
```

The API will be running at:

```
http://127.0.0.1:8000
```

Interactive API docs (Swagger UI) are available at:

```
http://127.0.0.1:8000/docs
```

---

## Roles and Permissions

| Action                    | viewer | analyst | admin |
|---------------------------|--------|---------|-------|
| View transactions         | yes    | yes     | yes   |
| Filter transactions       | yes    | yes     | yes   |
| View dashboard summary    | yes    | yes     | yes   |
| View category breakdown   | yes    | yes     | yes   |
| View monthly trends       | yes    | yes     | yes   |
| Create transactions       | no     | no      | yes   |
| Edit transactions         | no     | no      | yes   |
| Delete transactions       | no     | no      | yes   |
| View all users            | no     | no      | yes   |
| Create users              | no     | no      | yes   |
| Change user roles         | no     | no      | yes   |
| Deactivate users          | no     | no      | yes   |

---

## API Endpoints

### Auth

| Method | Endpoint      | Description              | Auth required |
|--------|---------------|--------------------------|---------------|
| POST   | /auth/login   | Login and get JWT token  | No            |

**Login example:**
```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=admin@example.com&password=admin123"
```

Response:
```json
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

---

### Users (admin only)

| Method | Endpoint              | Description          |
|--------|-----------------------|----------------------|
| GET    | /users/               | List all users       |
| POST   | /users/               | Create a new user    |
| PATCH  | /users/{id}/role      | Update a user's role |
| DELETE | /users/{id}           | Deactivate a user    |

**Create user request body:**
```json
{
  "name": "Jane Doe",
  "email": "jane@example.com",
  "password": "securepass",
  "role": "analyst"
}
```

---

### Transactions

| Method | Endpoint                  | Description                    | Who can access |
|--------|---------------------------|--------------------------------|----------------|
| GET    | /transactions/            | List all transactions          | All roles      |
| POST   | /transactions/            | Create a transaction           | Admin only     |
| PUT    | /transactions/{id}        | Update a transaction           | Admin only     |
| DELETE | /transactions/{id}        | Delete a transaction           | Admin only     |

**Filtering (query parameters on GET /transactions/):**

| Parameter   | Type   | Example              |
|-------------|--------|----------------------|
| type        | string | income or expense    |
| category    | string | Food                 |
| from_date   | date   | 2024-01-01           |
| to_date     | date   | 2024-12-31           |

**Create transaction request body:**
```json
{
  "amount": 5000.00,
  "type": "income",
  "category": "Salary",
  "date": "2024-06-01",
  "notes": "Monthly salary"
}
```

---

### Dashboard

| Method | Endpoint                   | Description                          | Who can access |
|--------|----------------------------|--------------------------------------|----------------|
| GET    | /dashboard/summary         | Total income, expenses, net balance  | All roles      |
| GET    | /dashboard/by-category     | Totals grouped by category and type  | All roles      |
| GET    | /dashboard/monthly-trend   | Monthly income and expense totals    | All roles      |
| GET    | /dashboard/recent          | Last 10 transactions                 | All roles      |

**Sample summary response:**
```json
{
  "total_income": 50000.00,
  "total_expenses": 32000.00,
  "net_balance": 18000.00
}
```

---

## Using the API with a Token

After logging in, pass the token in the Authorization header for all protected endpoints:

```bash
curl -H "Authorization: Bearer <your_token>" \
  http://127.0.0.1:8000/dashboard/summary
```

Or use the Swagger UI at `/docs` — click **Authorize** and paste your token there to test all endpoints interactively.

---

## Audit Logging

Every API request is automatically logged to the terminal with:

- HTTP method and path
- The user's email and role
- Response status code
- Time taken in milliseconds

Example log output:
```
2024-06-01 10:23:11 | POST /transactions | user=admin@example.com role=admin | status=201 | took=12.4ms
2024-06-01 10:23:15 | GET /dashboard/summary | user=viewer@example.com role=viewer | status=200 | took=5.1ms
```

---

## Assumptions Made

- SQLite is used as the database for simplicity. Switching to PostgreSQL only requires changing `DATABASE_URL` in `.env` — no other code changes needed.
- Soft delete is implemented for users via an `is_active` flag. Deactivated users cannot log in but their data is retained.
- Transactions are hard deleted. A soft delete approach can be added by adding an `is_deleted` column if needed.
- JWT tokens are stateless. There is no token blacklist, so logging out is handled client-side by discarding the token.
- The first admin user must be seeded manually via the Python shell (see setup instructions). After that, the admin can create more users through the API.
- All monetary amounts are stored as floats. For production use, `Decimal` with a fixed precision column would be more appropriate.

---

## Running on Python 3.12+

If you are on Python 3.12, replace the `@app.on_event("startup")` block in `main.py` with the newer lifespan approach:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan, title="Finance Dashboard API", ...)
```

---

## Common Issues

**Packages not found after install**

Make sure the venv is activated (you should see `(venv)` in your terminal) and use `python -m pip install` instead of just `pip install`.

**bcrypt or cryptography fails to build**

Upgrade pip first — newer pip fetches pre-built wheels and avoids compilation:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**Port already in use**

Run on a different port:

```bash
uvicorn main:app --reload --port 8001
```
