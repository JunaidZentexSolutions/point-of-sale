from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import SessionLocal
from models.user import User
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext

router = APIRouter(prefix="/mobile/auth", tags=["Mobile Auth"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "your-secret-key-change-this"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class LoginRequest(BaseModel):
    email: str
    password: str

class UserData(BaseModel):
    id: int
    full_name: str
    email: str
    role_id: int
    role_name: str
    is_active: bool

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserData

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@router.post("/login", response_model=LoginResponse)
def mobile_login(request: LoginRequest, db: Session = Depends(get_db)):
    print(f"📱 Login attempt for email: {request.email}")
    
    user = db.query(User).filter(User.email == request.email).first()
    
    if not user:
        print(f"❌ User not found: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # ✅ Try both: plain text and hashed password
    password_valid = False
    
    # Method 1: Plain text comparison
    if user.password == request.password:
        password_valid = True
    
    # Method 2: Hashed password comparison (bcrypt)
    if not password_valid:
        try:
            if pwd_context.verify(request.password, user.password):
                password_valid = True
        except:
            pass
    
    if not password_valid:
        print(f"❌ Password incorrect for: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    role_name = user.role.name if user.role else "OrderTaker"
    print(f"✅ Login successful for {request.email} (Role: {role_name})")
    
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": role_name}
    )
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserData(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            role_id=user.role_id,
            role_name=role_name,
            is_active=user.is_active
        )
    )