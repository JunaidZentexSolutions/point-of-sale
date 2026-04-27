from sqlalchemy import Column, Integer, String, Date, Enum, ForeignKey, Numeric, Text, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import enum


class InvoiceStatus(str, enum.Enum):
    draft = "draft"
    unpaid = "unpaid"
    paid = "paid"
    cancelled = "cancelled"


class PaymentStatus(str, enum.Enum):
    unpaid = "unpaid"
    partially_paid = "partially_paid"
    paid = "paid"


# ------------------------------
# MAIN INVOICE MODEL
# ------------------------------
class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String(50), unique=True, nullable=False)
    sales_order_id = Column(Integer, nullable=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="SET NULL"))
    invoice_date = Column(Date, nullable=False)
    due_date = Column(Date)
    status = Column(Enum(InvoiceStatus), default=InvoiceStatus.unpaid)
    subtotal_amount = Column(Numeric(10, 2), default=0.00)
    discount_amount = Column(Numeric(10, 2), default=0.00)
    tax_amount = Column(Numeric(10, 2), default=0.00)
    total_amount = Column(Numeric(10, 2), default=0.00)
    amount_paid = Column(Numeric(10, 2), default=0.00)
    balance_due = Column(Numeric(10, 2), default=0.00)
    payment_status = Column(Enum(PaymentStatus), default=PaymentStatus.unpaid)
    payment_method = Column(String(50))
    notes = Column(Text)
    created_by = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete")
    payments = relationship("InvoicePayment", back_populates="invoice", cascade="all, delete")


# ------------------------------
# INVOICE ITEMS
# ------------------------------
class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"))
    product_id = Column(Integer)
    description = Column(String(255))
    quantity = Column(Numeric(10, 2), default=1)
    unit_price = Column(Numeric(10, 2), default=0.00)
    discount = Column(Numeric(10, 2), default=0.00)
    tax_rate = Column(Numeric(5, 2), default=0.00)
    tax_amount = Column(Numeric(10, 2), default=0.00)
    total_price = Column(Numeric(10, 2), default=0.00)

    invoice = relationship("Invoice", back_populates="items")


# ------------------------------
# INVOICE PAYMENTS
# ------------------------------
class InvoicePayment(Base):
    __tablename__ = "invoice_payments"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"))
    payment_date = Column(Date, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    method = Column(String(50))
    reference_number = Column(String(100))
    remarks = Column(Text)

    invoice = relationship("Invoice", back_populates="payments")
