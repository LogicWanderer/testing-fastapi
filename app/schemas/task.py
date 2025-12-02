from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import date, datetime

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None

class TaskOut(BaseModel):
    id: UUID
    title: str
    description: str
    status: str
    priority: int
    owner_id: UUID
    created_at: datetime
    updated_at: datetime
    due_date: Optional[date]
    archived: bool

    class Config:
        from_attributes = True

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[int] = None
    due_date: Optional[date] = None
    archived: Optional[bool] = None
