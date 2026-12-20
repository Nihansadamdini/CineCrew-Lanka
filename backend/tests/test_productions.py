from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.session import Base, get_db
from app.main import app

# Tests run on a throw-away in-memory database, never on your real MySQL data.
engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

DIRECTOR, MEMBER_A, MEMBER_B = {"X-Demo-User": "1"}, {"X-Demo-User": "2"}, {"X-Demo-User": "3"}


def setup_production():
    pid = client.post("/api/productions", json={"title": "Test Film", "type": "film"}, headers=DIRECTOR).json()["id"]
    client.post(f"/api/productions/{pid}/members", json={"user_id": 2}, headers=DIRECTOR)
    tid = client.post(f"/api/productions/{pid}/tasks",
                      json={"title": "Scout locations", "assignee_id": 2}, headers=DIRECTOR).json()["id"]
    return pid, tid


def test_only_director_creates_production():
    r = client.post("/api/productions", json={"title": "X", "type": "film"}, headers=MEMBER_A)
    assert r.status_code == 403


def test_director_creates_and_lists_production():
    r = client.post("/api/productions", json={"title": "Teledrama", "type": "teledrama"}, headers=DIRECTOR)
    assert r.status_code == 201
    assert any(p["title"] == "Teledrama" for p in client.get("/api/productions", headers=DIRECTOR).json())


def test_member_sees_only_own_tasks():
    pid, _ = setup_production()
    client.post(f"/api/productions/{pid}/tasks", json={"title": "Not for A"}, headers=DIRECTOR)
    tasks = client.get(f"/api/productions/{pid}/tasks", headers=MEMBER_A).json()
    assert all(t["assignee_id"] == 2 for t in tasks) and len(tasks) == 1


def test_member_can_move_own_task_only_status():
    _, tid = setup_production()
    assert client.patch(f"/api/tasks/{tid}", json={"status": "in_progress"}, headers=MEMBER_A).status_code == 200
    assert client.patch(f"/api/tasks/{tid}", json={"title": "Hacked"}, headers=MEMBER_A).status_code == 403


def test_outsider_cannot_open_production():
    pid, _ = setup_production()
    assert client.get(f"/api/productions/{pid}", headers=MEMBER_B).status_code == 403


def test_only_director_deletes_task():
    _, tid = setup_production()
    assert client.delete(f"/api/tasks/{tid}", headers=MEMBER_A).status_code == 403
    assert client.delete(f"/api/tasks/{tid}", headers=DIRECTOR).status_code == 204
