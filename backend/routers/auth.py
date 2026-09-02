"""Authentication router with enhanced security and validation."""
import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm, HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from database import get_db, Base, engine
from models.user import User
from auth_utils import hash_password, verify_password, create_access_token, decode_access_token
from validators import validate_email, validate_username, validate_password_strength

router = APIRouter(prefix="/api/auth", tags=["auth"])
security = HTTPBearer()
Base.metadata.create_all(bind=engine)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Validate JWT token and return user."""
    token = credentials.credentials
    
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = int(payload.get("sub", 0))
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    email: str = Field(...)
    password: str = Field(..., min_length=8, max_length=128)

class ProfileResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    created_at: str

@router.post("/register", status_code=200)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if not validate_email(req.email):
        raise HTTPException(status_code=400, detail="Invalid email format")
    if not validate_username(req.username):
        raise HTTPException(status_code=400, detail="Username must be 3-30 alphanumeric chars")
    strong, errors = validate_password_strength(req.password)
    if not strong:
        raise HTTPException(status_code=400, detail="Password too weak: " + "; ".join(errors))
    
    existing = db.query(User).filter(
        (User.username == req.username) | (User.email == req.email)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    
    hashed_pwd = hash_password(req.password)
    user = User(
        username=req.username,
        email=req.email,
        hashed_password=hashed_pwd,
        is_active=True,
        created_at=datetime.utcnow().isoformat()
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return {"id": user.id, "username": user.username, "email": user.email, "message": "Account created successfully"}

@router.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login endpoint - returns JWT token."""
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")
    
    token = create_access_token(user.id, user.username)
    
    # Return simple dict (Pydantic model can cause serialization issues)
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 1800
    }

@router.get("/profile")
def get_profile(user: User = Depends(get_current_user)):
    return {"id": user.id, "username": user.username, "email": user.email, "is_active": user.is_active, "created_at": user.created_at}

@router.post("/profile/update")
def update_profile(email: str = None, current_password: str = None, new_password: str = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    changes = []
    if email:
        if not validate_email(email):
            raise HTTPException(status_code=400, detail="Invalid email format")
        existing = db.query(User).filter(User.email == email, User.id != user.id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already taken")
        user.email = email
        changes.append("email")
    if current_password and new_password:
        if not verify_password(current_password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Current password incorrect")
        strong, errors = validate_password_strength(new_password)
        if not strong:
            raise HTTPException(status_code=400, detail="New password too weak: " + "; ".join(errors))
        user.hashed_password = hash_password(new_password)
        changes.append("password")
    if changes:
        db.commit()
        return {"message": "Profile updated successfully", "updated_fields": changes}
    else:
        raise HTTPException(status_code=400, detail="No valid fields provided")
