from pydantic import BaseModel
from typing import Optional
from datetime import datetime, time

# CREATE
class ShopCreate(BaseModel):
    user_id: int  # ✅ New field - required
    name: str
    owner_name: str
    phone: str
    email: Optional[str] = None

    logo: Optional[str] = None

    address_line: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None

    latitude: Optional[float] = None
    longitude: Optional[float] = None

    currency: Optional[str] = "USD"
    tax_rate: Optional[float] = 0.0

    opening_time: Optional[time] = None
    closing_time: Optional[time] = None

    working_days: Optional[str] = None

    status: Optional[str] = "active"


# UPDATE
class ShopUpdate(BaseModel):
    user_id: Optional[int] = None  # ✅ New field - optional for update
    name: Optional[str] = None
    owner_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None

    logo: Optional[str] = None

    address_line: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None

    latitude: Optional[float] = None
    longitude: Optional[float] = None

    currency: Optional[str] = None
    tax_rate: Optional[float] = None

    opening_time: Optional[time] = None
    closing_time: Optional[time] = None

    working_days: Optional[str] = None

    status: Optional[str] = None


# RESPONSE
class ShopResponse(BaseModel):
    id: int
    user_id: int  # ✅ New field

    name: str
    owner_name: str
    phone: str
    email: Optional[str]

    logo: Optional[str]

    address_line: Optional[str]
    city: Optional[str]
    state: Optional[str]
    country: Optional[str]
    postal_code: Optional[str]

    latitude: Optional[float]
    longitude: Optional[float]

    currency: str
    tax_rate: float

    opening_time: Optional[time]
    closing_time: Optional[time]

    working_days: Optional[str]

    status: str

    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True