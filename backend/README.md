# CineCrew Lanka – Backend

FastAPI backend service for **CineCrew Lanka (Group 01)**.

> **Project Status:** Active Development (Submission Version)  
> Core modules listed below are implemented and ready for evaluation. Additional modules and full cross-module integration are still in progress.

## Current Implementation Status

| Module / Feature | Status | Notes |
|---|---|---|
| **Production Management Module** | Implemented | Production CRUD, team members, Kanban tasks, comments, role-based dashboards (`/api/dashboard`, `/api/productions`, `/api/tasks`) |
| **Database Migrations (Alembic)** | Configured | `alembic/` and `alembic.ini` included with roles and users models/seeds |
| **Authentication (JWT Login)** | In Progress | Currently uses temporary demo user header (`X-Demo-User`) for testing |
| **Other Planned Modules** | In Progress | Under ongoing development by respective team members |

For detailed documentation on the Production Management module (permission rules, test steps, and sample flow), see `docs/Production_Module_README.md`.

## Project Structure

```text
backend/
├── alembic/            # Database migration scripts
├── app/                # FastAPI application source code
│   ├── core/           # Configuration & temporary demo user helper
│   ├── models/         # SQLAlchemy database models
│   ├── routers/        # API route handlers
│   └── schemas/        # Pydantic request/response schemas
├── tests/              # Automated unit & API tests
├── alembic.ini         # Alembic configuration
└── requirements.txt    # Python dependencies
```

## Prerequisites

- **Python 3.10+** (recommended)
- **MySQL** database server (for persistent storage)

## Setup & Running Locally

### 1. Navigate to the backend directory and create a virtual environment
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment variables
Create a `.env` file inside `backend/` (or copy from `.env.example` if present) and configure your database connection URL and required settings.

### 4. Run database migrations (if applicable)
```bash
alembic upgrade head
```
*(Note: Tables for the Production Management module are also created automatically on startup via SQLAlchemy `create_all`.)*

### 5. Start the development server
```bash
uvicorn app.main:app --reload
```

- **API Base URL:** `http://127.0.0.1:8000`
- **Interactive Swagger Docs:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

## Running Tests

To run the automated tests for the Production Management module (uses an in-memory database so your MySQL data is not affected):

```bash
cd backend
venv\Scripts\activate
pytest tests/test_productions.py
```

## API Documentation

- Live interactive documentation is available at `http://127.0.0.1:8000/docs` while the server is running.
- Formal API documentation for submission is maintained in `Documents/05_API_Documentation`.

## Known Limitations

- The backend is in active development; not all planned modules are merged or completed in this submission.
- The Production Management module currently identifies callers via the `X-Demo-User` request header (`1` = Demo Director, `2` = Kamal, `3` = Nimali) until JWT authentication is integrated.
- User-referencing columns in the Production module (`director_id`, `user_id`, `assignee_id`, `author_id`) are currently indexed integers pending foreign-key migration once the `users` module is finalized.
