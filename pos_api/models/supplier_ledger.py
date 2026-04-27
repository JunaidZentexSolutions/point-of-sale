# models/supplier_ledger.py
from sqlalchemy import Column, Integer, String, Numeric, Text, TIMESTAMP, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import enum

class SupplierTransactionType(str, enum.Enum):
    PURCHASE = "purchase"
    PAYMENT = "payment"
    RETURN = "return"
    DEBIT_NOTE = "debit_note"
    ADJUSTMENT = "adjustment"

class SupplierLedger(Base):
    __tablename__ = "supplier_ledger"
    
    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    transaction_type = Column(Enum(SupplierTransactionType), nullable=False)
    invoice_number = Column(String(100), nullable=True)
    reference_number = Column(String(100), nullable=True)
    transaction_date = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    
    # Amount details
    debit = Column(Numeric(10, 2), default=0)  # We owe this amount to supplier
    credit = Column(Numeric(10, 2), default=0)  # We paid this amount to supplier
    balance = Column(Numeric(10, 2), default=0)  # Current balance (positive = we owe, negative = supplier owes us)
    
    # Payment details
    payment_method = Column(String(50), nullable=True)
    cheque_number = Column(String(50), nullable=True)
    bank_name = Column(String(100), nullable=True)
    
    # Description
    description = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    
    # Status
    is_reconciled = Column(Boolean, default=False)
    reconciled_date = Column(TIMESTAMP, nullable=True)
    
    # Metadata
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    supplier = relationship("Supplier", back_populates="ledger_entries")