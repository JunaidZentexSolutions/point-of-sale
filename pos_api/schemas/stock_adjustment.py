from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime

class StockAdjustmentBase(BaseModel):
    branch_id: int
    adjustment_date: date
    reason: Optional[str] = None
    notes: Optional[str] = None
    created_by: int

class StockAdjustmentCreate(StockAdjustmentBase):
    pass

class StockAdjustmentUpdate(StockAdjustmentBase):
    pass

class StockAdjustmentOut(StockAdjustmentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
