from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

ProdType = Literal["film", "teledrama", "short_film", "other"]
Status = Literal["todo", "in_progress", "in_review", "done"]
Priority = Literal["low", "medium", "high"]


class ProductionCreate(BaseModel):
    title: str
    type: ProdType
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ProductionOut(ProductionCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    director_id: int


class MemberCreate(BaseModel):
    user_id: int
    role_label: str = "Crew"


class MemberOut(MemberCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    production_id: int


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    due_date: Optional[date] = None
    priority: Priority = "medium"


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    due_date: Optional[date] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None


class TaskOut(TaskCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    production_id: int
    status: Status


class CommentCreate(BaseModel):
    content: str


class CommentOut(CommentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    task_id: int
    author_id: int
    created_at: datetime
