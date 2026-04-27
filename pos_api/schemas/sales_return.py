from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class SalesReturnBase(BaseModel):
    sales_order_id: int
    reason: Optional[str] = None

class SalesReturnCreate(SalesReturnBase):
    return_date: Optional[datetime] = None

class SalesReturnUpdate(SalesReturnBase):
    return_date: Optional[datetime] = None

class SalesReturnOut(SalesReturnBase):
    id: int
    return_date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
