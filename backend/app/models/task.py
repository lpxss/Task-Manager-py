from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional, List


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    priority: Optional[str] = "MEDIUM"
    due_date: Optional[date] = None
    assigned_user_ids: Optional[List[int]] = None
    
    class Config:
        # Permite validação de campos opcionais
        validate_assignment = True
        # Permite que campos opcionais sejam None
        use_enum_values = True


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    progress: Optional[int] = None
    priority: Optional[str] = None
    due_date: Optional[date] = None


class TaskAssign(BaseModel):
    user_ids: List[int]


class Task(BaseModel):
    id: int
    title: str
    description: str
    status: str
    progress: int
    priority: str
    due_date: Optional[date] = None
    created_at: datetime
    user_id: int
    assigned_user_ids: List[int] = []

