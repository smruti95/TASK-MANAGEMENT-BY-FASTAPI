from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.task_model import Task
from app.schemas.task_schema import TaskSchema, TaskCreate
from app.core.security import get_current_user, RoleChecker
from app.models.user_model import User
from typing import List, Optional
from app.utils.pagination import paginate
from app.utils.rate_limiter import limiter
from sqlalchemy import asc, desc


router = APIRouter()

# Role permissions
admin_manager = RoleChecker(["Admin", "Manager"])

@router.post("/", response_model=TaskSchema)
@limiter.limit("10/minute")  # Stricter limit for write operations
def create_task(
    request: Request,
    task: TaskCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(admin_manager)
):
    db_task = Task(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.get("/", response_model=List[TaskSchema])
@limiter.limit("30/minute")  # More lenient limit for read operations
def get_tasks(
    request: Request,
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user),
    page: int = 1, 
    limit: int = 10,
    status: Optional[str] = None,
    assigned_to: Optional[int] = None,
    project_id: Optional[int] = None,
    search: Optional[str] = None,
    sort_by: str = "id",
    sort_order: str = "asc"
):
    query = db.query(Task)
    
    # Filtering
    if status:
        query = query.filter(Task.status == status)
    if assigned_to:
        query = query.filter(Task.assigned_to == assigned_to)
    if project_id:
        query = query.filter(Task.project_id == project_id)
    if search:
        query = query.filter(
            (Task.title.ilike(f"%{search}%")) | (Task.description.ilike(f"%{search}%"))
        )
    
    # Ordering
    column = getattr(Task, sort_by, Task.id)
    if sort_order == "desc":
        query = query.order_by(desc(column))
    else:
        query = query.order_by(asc(column))

    return paginate(query, page=page, limit=limit)


@router.get("/{task_id}", response_model=TaskSchema)
@limiter.limit("30/minute")
def get_task(
    request: Request,
    task_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.put("/{task_id}", response_model=TaskSchema)
@limiter.limit("10/minute")
def update_task(
    request: Request,
    task_id: int, 
    task: TaskCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    for key, value in task.dict().items():
        setattr(db_task, key, value)
    
    db.commit()
    db.refresh(db_task)
    return db_task

@router.delete("/{task_id}")
@limiter.limit("10/minute")
def delete_task(
    request: Request,
    task_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted successfully"}

