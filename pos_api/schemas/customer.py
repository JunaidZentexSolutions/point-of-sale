from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# ---------------------------
# Base schema for Customer
# ---------------------------
class CustomerBase(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    is_walkin: Optional[bool] = False

# ---------------------------
# Schema for creating a customer
# ---------------------------
class CustomerCreate(CustomerBase):
    pass

# ---------------------------
# Schema for updating a customer
# ---------------------------
class CustomerUpdate(CustomerBase):
    pass

# ---------------------------
# Output schema for a customer (with ID and timestamps)
# ---------------------------
class Customer(CustomerBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
