from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user_model import User
from app.core.security import verify_password, create_access_token, create_refresh_token, create_reset_token, verify_reset_token
from app.schemas.user_schema import UserSchema, UserCreate, LoginSchema, Token, ForgotPasswordSchema, ResetPasswordSchema
from app.core.security import hash_password
from app.utils.rate_limiter import limiter


router = APIRouter()

@router.post("/register", response_model=UserSchema)
@limiter.limit("5/minute")  # Prevent spam registrations
def register(request: Request, user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pwd = hash_password(user.password)
    new_user = User(
        name=user.name,
        email=user.email,
        password=hashed_pwd,
        role=user.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=Token)
@limiter.limit("5/minute")  # Prevent brute-force login attempts
def login(request: Request, login_data: LoginSchema, db: Session = Depends(get_db)):
    """
    Login with email and password (JSON request)
    """
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.post("/forgot-password")
@limiter.limit("3/minute")  # Very strict - prevent abuse
def forgot_password(request: Request, data: ForgotPasswordSchema, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        # For security, you might want to return 200 anyway to avoid email enum
        raise HTTPException(status_code=404, detail="User not found")
    
    reset_token = create_reset_token(user.email)
    # Here you would typically send an email. For now, we return the token (Mocking)
    return {"message": "Reset token generated", "reset_token": reset_token}

@router.post("/reset-password")
@limiter.limit("3/minute")
def reset_password(request: Request, data: ResetPasswordSchema, db: Session = Depends(get_db)):
    email = verify_reset_token(data.token)
    if not email:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.password = hash_password(data.new_password)
    db.commit()
    return {"message": "Password updated successfully"}

@router.post("/logout")
@limiter.limit("10/minute")
def logout(request: Request):
    """
    In stateless JWT, logout is primarily handled by the client-side 
    clearing the stored token. This endpoint can be used to acknowledge 
    the logout or perform server-side side-effects if any (like blacklisting).
    """
    return {"message": "Successfully logged out"}




