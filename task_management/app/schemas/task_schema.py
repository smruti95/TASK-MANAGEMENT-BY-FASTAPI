from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: str = "Pending"
    assigned_to: Optional[int] = None
    project_id: int

class TaskCreate(TaskBase):
    pass

class TaskSchema(TaskBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
