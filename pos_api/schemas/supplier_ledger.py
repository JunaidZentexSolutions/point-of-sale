# schemas/supplier_ledger.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum

class SupplierTransactionType(str, Enum):
    PURCHASE = "purchase"
    PAYMENT = "payment"
    RETURN = "return"
    DEBIT_NOTE = "debit_note"
    ADJUSTMENT = "adjustment"

class SupplierLedgerBase(BaseModel):
    supplier_id: int
    transaction_type: SupplierTransactionType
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

class SupplierLedgerCreate(SupplierLedgerBase):
    pass

class SupplierLedgerUpdate(BaseModel):
    description: Optional[str] = None
    notes: Optional[str] = None
    is_reconciled: Optional[bool] = None

class SupplierLedgerOut(SupplierLedgerBase):
    id: int
    balance: float
    is_reconciled: bool
    reconciled_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True