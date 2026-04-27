from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# --------------------------
# Base company schema
# --------------------------
class CompanyBase(BaseModel):
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = True
    image_path: Optional[str] = None  # Logo path

# --------------------------
# For creating a new company
# --------------------------
class CompanyCreate(CompanyBase):
    pass

# --------------------------
# For updating the company
# --------------------------
class CompanyUpdate(CompanyBase):
    pass

# --------------------------
# Response model
# --------------------------
class Company(CompanyBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # Enable reading from ORM objects
