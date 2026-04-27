from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from typing import Optional
from enum import Enum

class RefundMethodEnum(str, Enum):
    cash = "cash"
    bank_transfer = "bank_transfer"
    mobile_wallet = "mobile_wallet"
    store_credit = "store_credit"

class SalesReturnPaymentBase(BaseModel):
    sales_return_id: int
    refund_method: RefundMethodEnum
    refund_amount: Decimal
    reference_no: Optional[str] = None

class SalesReturnPaymentCreate(SalesReturnPaymentBase):
    refund_date: Optional[datetime] = None

class SalesReturnPaymentUpdate(SalesReturnPaymentBase):
    refund_date: Optional[datetime] = None

class SalesReturnPaymentOut(SalesReturnPaymentBase):
    id: int
    refund_date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
