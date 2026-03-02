from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user_model import User
from app.schemas.user_schema import UserSchema
from app.core.security import get_current_user_email
from typing import List, Optional
from app.utils.pagination import paginate
from app.utils.rate_limiter import limiter
from sqlalchemy import asc, desc


router = APIRouter()

@router.get("/", response_model=List[UserSchema])
@limiter.limit("30/minute")
def get_users(
    request: Request,
    db: Session = Depends(get_db), 
    current_user_email: str = Depends(get_current_user_email), 
    page: int = 1, 
    limit: int = 10,
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    sort_by: str = "id",
    sort_order: str = "asc"
):
    query = db.query(User)
    
    # Filtering
    if role:
        query = query.filter(User.role == role)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) | (User.email.ilike(f"%{search}%"))
        )
    
    # Ordering
    column = getattr(User, sort_by, User.id)
    if sort_order == "desc":
        query = query.order_by(desc(column))
    else:
        query = query.order_by(asc(column))

    return paginate(query, page=page, limit=limit)



@router.get("/{user_id}", response_model=UserSchema)
@limiter.limit("30/minute")
def get_user(request: Request, user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
