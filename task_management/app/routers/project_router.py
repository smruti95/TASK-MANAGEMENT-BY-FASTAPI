from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.project_model import Project
from app.schemas.project_schema import ProjectSchema, ProjectCreate
from app.models.user_model import User
from app.core.security import get_current_user, RoleChecker
from typing import List, Optional
from app.utils.pagination import paginate
from app.utils.rate_limiter import limiter
from sqlalchemy import asc, desc


router = APIRouter()

# Role permissions
admin_only = RoleChecker(["Admin"])
admin_manager = RoleChecker(["Admin", "Manager"])

@router.post("/", response_model=ProjectSchema)
@limiter.limit("10/minute")
def create_project(
    request: Request,
    project: ProjectCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(admin_manager)
):
    db_project = Project(**project.dict(), created_by=current_user.id) 
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/", response_model=List[ProjectSchema])
@limiter.limit("30/minute")
def get_projects(
    request: Request,
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user), 
    page: int = 1, 
    limit: int = 10,
    search: Optional[str] = None,
    sort_by: str = "id",
    sort_order: str = "asc"
):
    query = db.query(Project)
    
    # Filtering
    if search:
        query = query.filter(
            (Project.name.ilike(f"%{search}%")) | (Project.description.ilike(f"%{search}%"))
        )
    
    # Ordering
    column = getattr(Project, sort_by, Project.id)
    if sort_order == "desc":
        query = query.order_by(desc(column))
    else:
        query = query.order_by(asc(column))

    return paginate(query, page=page, limit=limit)



@router.get("/{project_id}", response_model=ProjectSchema)
@limiter.limit("30/minute")
def get_project(
    request: Request,
    project_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.put("/{project_id}", response_model=ProjectSchema)
@limiter.limit("10/minute")
def update_project(
    request: Request,
    project_id: int, 
    project: ProjectCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    for key, value in project.dict().items():
        setattr(db_project, key, value)
    
    db.commit()
    db.refresh(db_project)
    return db_project

@router.delete("/{project_id}")
@limiter.limit("10/minute")
def delete_project(
    request: Request,
    project_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only)
):
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(db_project)
    db.commit()
    return {"message": "Project deleted successfully"}
