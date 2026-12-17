from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.demo_user import DEMO_USERS, get_current_user
from app.database.session import get_db
from app.models.production import Production, ProductionMember, Task, TaskComment
from app.schemas.production import (
    CommentCreate, CommentOut, MemberCreate, MemberOut,
    ProductionCreate, ProductionOut, TaskCreate, TaskOut, TaskUpdate,
)

# Use Member 6's notify() when it exists; until then just print.
try:
    from app.services.notifications import notify
except ImportError:
    def notify(user_id: int, type: str, message: str):
        print(f"[NOTIFY] user={user_id} type={type}: {message}")

router = APIRouter(prefix="/api/productions", tags=["Productions"])
tasks_router = APIRouter(prefix="/api/tasks", tags=["Tasks"])
misc_router = APIRouter(prefix="/api", tags=["Dashboard"])

STATUSES = ["todo", "in_progress", "in_review", "done"]


# ---------- helpers (permission rules live here) ----------
def get_prod(db: Session, pid: int) -> Production:
    prod = db.get(Production, pid)
    if not prod:
        raise HTTPException(404, "Production not found")
    return prod


def is_director(user, prod) -> bool:
    return user["role"] == "director" and prod.director_id == user["id"]


def is_member(db, prod, user) -> bool:
    return db.query(ProductionMember).filter_by(production_id=prod.id, user_id=user["id"]).first() is not None


def require_access(db, prod, user):
    if not (is_director(user, prod) or is_member(db, prod, user)):
        raise HTTPException(403, "You do not have access to this production")


def require_director(user, prod):
    if not is_director(user, prod):
        raise HTTPException(403, "Only the director of this production can do this")


def get_task(db: Session, tid: int) -> Task:
    task = db.get(Task, tid)
    if not task:
        raise HTTPException(404, "Task not found")
    return task


# ---------- productions ----------
@router.post("", response_model=ProductionOut, status_code=201)
def create_production(data: ProductionCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user["role"] != "director":
        raise HTTPException(403, "Only directors can create productions")
    prod = Production(**data.model_dump(), director_id=user["id"])
    db.add(prod)
    db.commit()
    db.refresh(prod)
    return prod


@router.get("", response_model=list[ProductionOut])
def list_productions(db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user["role"] == "director":
        return db.query(Production).filter_by(director_id=user["id"]).all()
    ids = [m.production_id for m in db.query(ProductionMember).filter_by(user_id=user["id"])]
    return db.query(Production).filter(Production.id.in_(ids)).all() if ids else []


@router.get("/{pid}", response_model=ProductionOut)
def read_production(pid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prod = get_prod(db, pid)
    require_access(db, prod, user)
    return prod


@router.put("/{pid}", response_model=ProductionOut)
def update_production(pid: int, data: ProductionCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prod = get_prod(db, pid)
    require_director(user, prod)
    for k, v in data.model_dump().items():
        setattr(prod, k, v)
    db.commit()
    db.refresh(prod)
    return prod


@router.delete("/{pid}", status_code=204)
def delete_production(pid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prod = get_prod(db, pid)
    require_director(user, prod)
    db.delete(prod)
    db.commit()


# ---------- team members ----------
@router.get("/{pid}/members", response_model=list[MemberOut])
def list_members(pid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prod = get_prod(db, pid)
    require_access(db, prod, user)
    return prod.members


@router.post("/{pid}/members", response_model=MemberOut, status_code=201)
def add_member(pid: int, data: MemberCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prod = get_prod(db, pid)
    require_director(user, prod)
    if data.user_id not in DEMO_USERS:
        raise HTTPException(404, "User not found")
    if db.query(ProductionMember).filter_by(production_id=pid, user_id=data.user_id).first():
        raise HTTPException(409, "Already a member")
    member = ProductionMember(production_id=pid, **data.model_dump())
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@router.delete("/{pid}/members/{user_id}", status_code=204)
def remove_member(pid: int, user_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prod = get_prod(db, pid)
    require_director(user, prod)
    db.query(ProductionMember).filter_by(production_id=pid, user_id=user_id).delete()
    db.commit()


# ---------- tasks ----------
@router.get("/{pid}/tasks", response_model=list[TaskOut])
def list_tasks(pid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prod = get_prod(db, pid)
    require_access(db, prod, user)
    q = db.query(Task).filter_by(production_id=pid)
    if not is_director(user, prod):  # team members only see their own tasks
        q = q.filter(Task.assignee_id == user["id"])
    return q.order_by(Task.id).all()


@router.post("/{pid}/tasks", response_model=TaskOut, status_code=201)
def create_task(pid: int, data: TaskCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prod = get_prod(db, pid)
    require_director(user, prod)
    task = Task(production_id=pid, **data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    if task.assignee_id:
        notify(task.assignee_id, "task_assigned", f"You were assigned: {task.title}")
    return task


@tasks_router.patch("/{tid}", response_model=TaskOut)
def update_task(tid: int, data: TaskUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    task = get_task(db, tid)
    changes = data.model_dump(exclude_unset=True)
    if is_director(user, task.production):
        pass
    elif task.assignee_id == user["id"] and set(changes) <= {"status"}:
        pass  # a team member may only move their own task
    else:
        raise HTTPException(403, "Team members can only move their own tasks")
    old_assignee = task.assignee_id
    for k, v in changes.items():
        setattr(task, k, v)
    db.commit()
    db.refresh(task)
    if task.assignee_id and task.assignee_id != old_assignee:
        notify(task.assignee_id, "task_assigned", f"You were assigned: {task.title}")
    return task


@tasks_router.delete("/{tid}", status_code=204)
def delete_task(tid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    task = get_task(db, tid)
    require_director(user, task.production)  # only the director deletes tasks
    db.delete(task)
    db.commit()


# ---------- comments ----------
def check_task_access(db, task, user):
    if not (is_director(user, task.production) or task.assignee_id == user["id"]):
        raise HTTPException(403, "You can only comment on your own tasks")


@tasks_router.get("/{tid}/comments", response_model=list[CommentOut])
def list_comments(tid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    task = get_task(db, tid)
    check_task_access(db, task, user)
    return task.comments


@tasks_router.post("/{tid}/comments", response_model=CommentOut, status_code=201)
def add_comment(tid: int, data: CommentCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    task = get_task(db, tid)
    check_task_access(db, task, user)
    comment = TaskComment(task_id=tid, author_id=user["id"], content=data.content)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


# ---------- dashboards + demo users ----------
@misc_router.get("/demo-users")
def demo_users():
    return list(DEMO_USERS.values())


@misc_router.get("/dashboard")
def dashboard(db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user["role"] == "director":
        ids = [p.id for p in db.query(Production).filter_by(director_id=user["id"])]
        tasks = db.query(Task).filter(Task.production_id.in_(ids)).all() if ids else []
        prod_count = len(ids)
    else:
        prod_count = db.query(ProductionMember).filter_by(user_id=user["id"]).count()
        tasks = db.query(Task).filter_by(assignee_id=user["id"]).all()
    today = date.today()
    return {
        "role": user["role"],
        "productions": prod_count,
        "tasks_total": len(tasks),
        "by_status": {s: sum(1 for t in tasks if t.status == s) for s in STATUSES},
        "overdue": sum(1 for t in tasks if t.due_date and t.due_date < today and t.status != "done"),
    }
