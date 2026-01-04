from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional


class SubtaskCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    priority: Optional[str] = "MEDIUM"
    due_date: Optional[date] = None


class SubtaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[date] = None


class Subtask(BaseModel):
    id: int
    task_id: int
    title: str
    description: str
    status: str
    priority: str
    due_date: Optional[date] = None
    created_at: datetime

