from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date
from models.purchase_payment import PaymentModeEnum

class PurchasePaymentBase(BaseModel):
    purchase_order_id: int
    payment_date: date
    payment_mode: PaymentModeEnum
    amount_paid: float
    reference_no: Optional[str] = None

class PurchasePaymentCreate(PurchasePaymentBase):
    pass

class PurchasePaymentUpdate(BaseModel):
    payment_date: Optional[date]
    payment_mode: Optional[PaymentModeEnum]
    amount_paid: Optional[float]
    reference_no: Optional[str]

class PurchasePaymentOut(PurchasePaymentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
