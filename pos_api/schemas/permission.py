from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class PermissionBase(BaseModel):
    name: str
    description: Optional[str] = None

class PermissionCreate(PermissionBase):
    pass

class PermissionUpdate(BaseModel):
    name: Optional[str]
    description: Optional[str]

class PermissionOut(PermissionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True  # you're using Pydantic v2
