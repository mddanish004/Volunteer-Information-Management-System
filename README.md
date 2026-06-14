# NayePankh Volunteer Information Management System (VIMS)

Backend API for managing volunteers, events, participation records, attendance, and administrative operations for **NayePankh Foundation** — an Indian NGO working towards uplifting underprivileged communities through food distribution, education, clothing donation, sanitary hygiene awareness, and volunteer-driven community initiatives.

## Features

- Role-based registration and login (`ADMIN`, `VOLUNTEER`)
- JWT authentication with protected routes
- Volunteer profile management with full name support
- Event creation, registration, and participant tracking
- Attendance marking and history
- Admin dashboard and analytics overview
- Consistent JSON API responses
- Auto-generated Swagger and OpenAPI documentation
- PostgreSQL database with Alembic migrations
- Pytest test suite

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Framework | FastAPI |
| ORM | SQLModel |
| Database | Supabase PostgreSQL |
| Auth | JWT + Passlib (bcrypt) |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Server | Uvicorn |
| Testing | Pytest + httpx |

## Quick Start

### 1. Clone and install

```bash
git clone <your-repository-url>
cd vims
python3 -m pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set your values:

| Variable | Description |
|---|---|
| `DATABASE_URL` | Supabase PostgreSQL connection string |
| `JWT_SECRET_KEY` | Long random secret for signing JWT tokens |
| `JWT_ALGORITHM` | JWT algorithm (default: `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry in minutes (default: `60`) |
| `TEST_DATABASE_URL` | Optional separate database URL for tests |

Example `DATABASE_URL`:

```
postgresql://postgres:yourpassword@db.yourproject.supabase.co:5432/postgres
```

If your database password contains special characters such as `@`, `#`, or `%`, URL-encode them in `DATABASE_URL`. For example, `vims@nayepankh` becomes `vims%40nayepankh`.

### 3. Set up the database

1. Create a project on [Supabase](https://supabase.com)
2. Copy the PostgreSQL connection string from **Project Settings → Database**
3. Run migrations:

```bash
python3 -m alembic upgrade head
```

### 4. Start the server

```bash
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

For auto-reload during development, use an external terminal:

```bash
python3 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API:

- Base URL: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

## Role-Based Registration and Login

VIMS supports two roles: `ADMIN` and `VOLUNTEER`. Both roles must provide `full_name` during registration.

### Register as Volunteer

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Rahul Sharma",
    "email": "rahul@example.com",
    "password": "password123",
    "role": "VOLUNTEER"
  }'
```

### Register as Admin

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Admin User",
    "email": "admin@example.com",
    "password": "password123",
    "role": "ADMIN"
  }'
```

If `role` is omitted, the user is registered as `VOLUNTEER`.

### Login

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "password123"
  }'
```

Login response:

```json
{
  "success": true,
  "message": "Admin login successful",
  "data": {
    "access_token": "eyJ...",
    "token_type": "bearer",
    "role": "ADMIN",
    "id": "uuid",
    "full_name": "Admin User",
    "email": "admin@example.com"
  }
}
```

Use the token in protected routes:

```
Authorization: Bearer <access_token>
```

## API Endpoints

All endpoints are prefixed with `/api/v1`.

### Auth

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | Public | Register with `full_name` and role |
| POST | `/auth/login` | Public | Login and receive JWT with role info |
| GET | `/auth/me` | Bearer | Get current user info |

### Volunteers

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/volunteers` | Bearer | Create volunteer profile with `full_name` |
| GET | `/volunteers` | Admin | List all volunteers |
| GET | `/volunteers/{id}` | Bearer | Get volunteer by ID |
| PUT | `/volunteers/{id}` | Bearer | Update volunteer profile |
| DELETE | `/volunteers/{id}` | Admin | Delete volunteer profile |
| GET | `/volunteers/profile/me` | Bearer | Get own volunteer profile |

### Events

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/events` | Admin | Create event |
| GET | `/events` | Bearer | List all events |
| GET | `/events/{id}` | Bearer | Get event by ID |
| PUT | `/events/{id}` | Admin | Update event |
| DELETE | `/events/{id}` | Admin | Delete event |
| POST | `/events/{id}/register` | Volunteer | Register for event |
| GET | `/events/{id}/participants` | Admin | List event participants |

### Attendance

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/attendance/mark` | Admin | Mark volunteer attendance |
| GET | `/attendance/event/{event_id}` | Admin | Get attendance by event |
| GET | `/attendance/volunteer/{volunteer_id}` | Bearer | Get attendance by volunteer |

### Analytics

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/analytics/overview` | Admin | Get system overview stats |

### Admin

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/admin/dashboard` | Admin | Admin dashboard summary |
| GET | `/admin/volunteers` | Admin | List all volunteers |
| GET | `/admin/events` | Admin | List all events |

## Response Format

Success:

```json
{
  "success": true,
  "message": "Volunteer created successfully",
  "data": {}
}
```

Error:

```json
{
  "success": false,
  "message": "Validation failed",
  "errors": []
}
```

## Running Tests

Ensure `DATABASE_URL` or `TEST_DATABASE_URL` is set in `.env`, then run:

```bash
python3 -m pytest -v
```

The test suite covers:

- Auth: registration, login, role-based access, `/auth/me`
- Volunteers: profile CRUD, RBAC, full name handling
- Events: admin CRUD, volunteer restrictions, participants
- Registrations: event signup and duplicate prevention
- Attendance: marking and retrieval
- Admin and analytics endpoints

## Project Structure

```
vims/
├── app/
│   ├── api/v1/          API route handlers
│   ├── auth/            JWT, password hashing, RBAC
│   ├── database/        Config and session management
│   ├── models/          SQLModel database models
│   ├── schemas/         Pydantic request/response schemas
│   ├── services/        Business logic
│   ├── utils/           Response helpers
│   └── main.py          FastAPI application entry point
├── alembic/             Database migrations
├── tests/               Pytest test suite
├── .env.example         Environment variable template
├── alembic.ini          Alembic configuration
├── pytest.ini           Pytest configuration
├── requirements.txt     Python dependencies
└── README.md
```

## Security Notes

- Never commit `.env` to version control
- Use a strong random value for `JWT_SECRET_KEY` in production
- This project is intended for educational and internship use
- Open admin registration is enabled for simplicity in development/demo environments

## License

This project is built for a selection task submission for NayePankh Foundation Technical Internship(Backend Development).
