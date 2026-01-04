from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class Notification(BaseModel):
    id: int
    user_id: int
    message: str
    read: bool
    created_at: datetime


class NotificationRead(BaseModel):
    read: bool = True

