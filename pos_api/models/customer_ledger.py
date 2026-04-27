# models/customer_ledger.py
from sqlalchemy import Column, Integer, String, Numeric, Text, TIMESTAMP, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import enum

class TransactionType(str, enum.Enum):
    SALE = "sale"
    PAYMENT = "payment"
    REFUND = "refund"
    CREDIT_NOTE = "credit_note"
    ADJUSTMENT = "adjustment"

class CustomerLedger(Base):
    __tablename__ = "customer_ledger"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    transaction_type = Column(Enum(TransactionType), nullable=False)
    invoice_number = Column(String(100), nullable=True)
    reference_number = Column(String(100), nullable=True)
    transaction_date = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    
    # Amount details
    debit = Column(Numeric(10, 2), default=0)  # Customer owes this amount
    credit = Column(Numeric(10, 2), default=0)  # Customer paid this amount
    balance = Column(Numeric(10, 2), default=0)  # Current balance (positive = customer owes, negative = customer has credit)
    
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
    customer = relationship("Customer", back_populates="ledger_entries")