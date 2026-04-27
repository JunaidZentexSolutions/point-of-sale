from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UnitBase(BaseModel):
    name: str
    item: str
    description: Optional[str] = None
    is_active: Optional[bool] = True

class UnitCreate(UnitBase):
    pass

class UnitUpdate(BaseModel):
    name: Optional[str] = None
    item: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class UnitOut(UnitBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
