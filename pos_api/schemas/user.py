from pydantic import BaseModel, EmailStr
from typing import Optional, List

# ======================
# Base User Schema
# ======================
class UserBase(BaseModel):
    full_name: str
    email: EmailStr
    role_id: Optional[int] = None
    is_active: Optional[bool] = True

# ======================
# Create User
# ======================
class UserCreate(UserBase):
    password: str

# ======================
# Update User
# ======================
class UserUpdate(UserBase):
    password: Optional[str] = None

# ======================
# Output User
# ======================
class UserOut(UserBase):
    id: int

    class Config:
        from_attributes = True  # Pydantic v2 replacement of orm_mode

# ======================
# Auth / Login Schemas
# ======================
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# ======================
# User info for token response
# ======================
class UserResponse(BaseModel):
    id: int
    role_id: Optional[int]
    permissions: List[str] = []

# ======================
# Token + User info response
# ======================
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
