# Production Management Module

Part of CineCrew Lanka (Group 01). Covers FR06 (production projects), FR07 (production Kanban board) and the Director and Production team member dashboards (part of FR14).

## What it does

A director creates a production (film, teledrama, short film or other), adds team members, and manages tasks on a Kanban board with four columns: To Do, In Progress, In Review and Done. Tasks have an assignee, due date, priority and comments, and are moved between columns by drag and drop. A production team member sees only the productions they were added to and only the tasks assigned to them, and can move those tasks forward. Each of the two roles has a small dashboard.

### Permission rules

| Action | Director (owner) | Team member | Outsider |
|---|---|---|---|
| Create or edit a production | Yes | No | No |
| View a production | Yes | Yes, if added | No |
| Add or remove team members | Yes | No | No |
| Create or assign a task | Yes | No | No |
| View tasks | All tasks | Own tasks only | No |
| Move a task | Yes | Own tasks only | No |
| Delete a task | Yes | No | No |
| Comment on a task | Yes | Own tasks only | No |

The rules are enforced in the backend, in the helper functions at the top of `backend/app/routers/productions.py`.

## Where the code is

Backend (`backend/`):

| File | Purpose |
|---|---|
| `app/models/production.py` | Tables: `productions`, `production_members`, `tasks`, `task_comments` |
| `app/schemas/production.py` | Request and response models |
| `app/routers/productions.py` | API endpoints and permission rules |
| `app/core/demo_user.py` | Temporary demo login (see Known limitations) |
| `tests/test_productions.py` | 6 unit tests |

Frontend (`frontend/cinecrew-frontend/src/app/features/productions/`):

| File | Purpose |
|---|---|
| `production.models.ts` | TypeScript types |
| `production.service.ts` | Calls to the API |
| `pages/productions-page/` | Productions list and dashboard (route `/productions`) |
| `pages/production-board-page/` | Kanban board with task details (route `/productions/:id`) |

## API endpoints

| Method | Path | Who |
|---|---|---|
| GET | `/api/dashboard` | Director or team member |
| POST | `/api/productions` | Director |
| GET | `/api/productions` | Director (own) or team member (joined) |
| GET, PUT, DELETE | `/api/productions/{pid}` | GET: director or member. PUT, DELETE: owning director |
| GET, POST | `/api/productions/{pid}/members` | GET: director or member. POST: owning director |
| DELETE | `/api/productions/{pid}/members/{user_id}` | Owning director |
| GET, POST | `/api/productions/{pid}/tasks` | GET: director (all) or member (own). POST: owning director |
| PATCH | `/api/tasks/{tid}` | Director (any field) or assignee (status only) |
| DELETE | `/api/tasks/{tid}` | Owning director |
| GET, POST | `/api/tasks/{tid}/comments` | Director or the task's assignee |

Full request and response examples are in the API documentation (`Documents/05_API_Documentation`). The running backend also lists them at http://127.0.0.1:8000/docs.

## Database tables

| Table | Main columns |
|---|---|
| `productions` | id, title, type, start_date, end_date, director_id, created_at |
| `production_members` | id, production_id, user_id, role_label (unique per production and user) |
| `tasks` | id, production_id, title, description, assignee_id, due_date, priority, status, created_at |
| `task_comments` | id, task_id, author_id, content, created_at |

Deleting a production removes its members, tasks and comments. Deleting a task removes its comments. The tables are created automatically when the backend starts. The ER diagram and data dictionary are in `Documents/04_Database_Design`.

## Running the module

Set up the backend and frontend as described in the main README (database, `.env`, `pip install -r requirements.txt`, `npm install`). Then:

```bash
# terminal 1
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload

# terminal 2
cd frontend/cinecrew-frontend
npm start
```

Open http://localhost:4200/productions. Use the "Viewing as" dropdown to switch between the demo users.

### Quick check

1. As **Demo Director**, create a production and open its board.
2. Add Kamal to the team, create a task and assign it to him.
3. Drag the task to In Progress and refresh. It stays there.
4. Switch to **Kamal**. He sees only his task, cannot delete it, and can move it to In Review and comment.
5. Switch to **Nimali**. She sees no productions, and opening the board gives a 403 error, which is correct.

## Running the tests

```bash
cd backend
venv\Scripts\activate
pytest tests/test_productions.py
```

The 6 tests use an in-memory database, so your MySQL data is not touched. They check the permission rules: who may create a production, who may see it, who may move or delete a task, and who may comment.

## Notifications

When a task is assigned, the router calls `notify(user_id, type, message)`. It uses the shared notification service when it is available and otherwise prints the message in the server terminal. Due-date reminders are handled by the notification scheduler, not by this module. The dashboards already show an Overdue count.

## Known limitations

- The module uses a temporary demo user. The caller is identified by the `X-Demo-User` request header (1 = Demo Director, 2 = Kamal, 3 = Nimali) until the JWT login service is connected. Only the function `get_current_user` in `app/core/demo_user.py` has to change when login is connected, and the endpoints and rules stay the same.
- The columns that point to users (`director_id`, `user_id`, `assignee_id`, `author_id`) are plain indexed integers for now. The foreign key constraints to the `users` table will be added with a migration once login is merged.
- Tables are created with SQLAlchemy `create_all`. Alembic migrations are planned.
- There are no automated frontend tests.

## Owner

Member 2, Group 01.
