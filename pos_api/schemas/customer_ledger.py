# schemas/customer_ledger.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum

class TransactionType(str, Enum):
    SALE = "sale"
    PAYMENT = "payment"
    REFUND = "refund"
    CREDIT_NOTE = "credit_note"
    ADJUSTMENT = "adjustment"

class CustomerLedgerBase(BaseModel):
    customer_id: int
    transaction_type: TransactionType
    invoice_number: Optional[str] = None
    reference_number: Optional[str] = None
    transaction_date: Optional[datetime] = None
    debit: float = 0
    credit: float = 0
    payment_method: Optional[str] = None
    cheque_number: Optional[str] = None
    bank_name: Optional[str] = None
    description: Optional[str] = None
    notes: Optional[str] = None

class CustomerLedgerCreate(CustomerLedgerBase):
    pass

class CustomerLedgerUpdate(BaseModel):
    description: Optional[str] = None
    notes: Optional[str] = None
    is_reconciled: Optional[bool] = None

class CustomerLedgerOut(CustomerLedgerBase):
    id: int
    balance: float
    is_reconciled: bool
    reconciled_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True