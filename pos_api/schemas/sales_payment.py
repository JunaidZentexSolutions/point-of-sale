from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from typing import Optional
from enum import Enum


class PaymentMethodEnum(str, Enum):
    cash = "cash"
    credit_card = "credit_card"
    debit_card = "debit_card"
    bank_transfer = "bank_transfer"
    mobile_wallet = "mobile_wallet"


# -----------------------
# Base Schema
# -----------------------
class SalesPaymentBase(BaseModel):
    sales_order_id: int
    payment_method: PaymentMethodEnum
    amount: Decimal
    reference_no: Optional[str] = None


# -----------------------
# Create Schema
# -----------------------
class SalesPaymentCreate(SalesPaymentBase):
    payment_date: Optional[datetime] = None


# -----------------------
# Update Schema (FIXED)
# All fields optional now
# -----------------------
class SalesPaymentUpdate(BaseModel):
    sales_order_id: Optional[int] = None
    payment_method: Optional[PaymentMethodEnum] = None
    amount: Optional[Decimal] = None
    reference_no: Optional[str] = None
    payment_date: Optional[datetime] = None


# -----------------------
# Output Schema
# -----------------------
class SalesPaymentOut(BaseModel):
    id: int
    sales_order_id: int
    payment_date: datetime
    payment_method: PaymentMethodEnum
    amount: Decimal
    reference_no: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
