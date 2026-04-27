from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BranchBase(BaseModel):
    name: str
    parent_branch_id: Optional[int] = None
    address: Optional[str] = None
    contact: Optional[str] = None
    is_active: Optional[bool] = True


class BranchCreate(BranchBase):
    pass


class BranchUpdate(BaseModel):
    name: Optional[str] = None
    parent_branch_id: Optional[int] = None
    address: Optional[str] = None
    contact: Optional[str] = None
    is_active: Optional[bool] = None


class BranchOut(BranchBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # ✅ Required in Pydantic v2
