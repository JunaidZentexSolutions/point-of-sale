from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from models.purchase_order import PurchaseStatusEnum

class PurchaseOrderBase(BaseModel):
    supplier_id: int
    branch_id: int
    purchase_date: date
    total_amount: float
    order_discount: Optional[float] = 0.0
    order_tax: Optional[float] = 0.0
    status: Optional[PurchaseStatusEnum] = PurchaseStatusEnum.pending

class PurchaseOrderCreate(PurchaseOrderBase):
    pass

class PurchaseOrderUpdate(BaseModel):
    supplier_id: Optional[int] = None
    branch_id: Optional[int] = None
    purchase_date: Optional[date] = None
    total_amount: Optional[float] = None
    order_discount: Optional[float] = None
    order_tax: Optional[float] = None
    status: Optional[PurchaseStatusEnum] = None

class PurchaseOrderOut(PurchaseOrderBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True