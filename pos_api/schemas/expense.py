from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date
from models.expense import PaymentMethodEnum

class ExpenseBase(BaseModel):
    branch_id: int
    expense_category_id: int
    amount: float
    description: Optional[str] = None
    expense_date: date
    payment_method: PaymentMethodEnum
    reference_no: Optional[str] = None
    created_by: int

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(BaseModel):
    branch_id: Optional[int]
    expense_category_id: Optional[int]
    amount: Optional[float]
    description: Optional[str]
    expense_date: Optional[date]
    payment_method: Optional[PaymentMethodEnum]
    reference_no: Optional[str]
    created_by: Optional[int]

class ExpenseOut(ExpenseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
