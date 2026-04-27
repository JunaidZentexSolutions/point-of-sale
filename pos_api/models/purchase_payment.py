from sqlalchemy import Column, Integer, ForeignKey, Date, DECIMAL, String, Enum, TIMESTAMP
from sqlalchemy.sql import func
from database import Base
import enum

class PaymentModeEnum(str, enum.Enum):
    cash = "cash"
    credit = "credit"
    debit_card = "debit_card"
    bank_transfer = "bank_transfer"
    cheque = "cheque"
    other = "other"

class PurchasePayment(Base):
    __tablename__ = "purchase_payments"

    id = Column(Integer, primary_key=True, index=True)
    purchase_order_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=False)
    payment_date = Column(Date, nullable=False)
    payment_mode = Column(Enum(PaymentModeEnum), nullable=False)
    amount_paid = Column(DECIMAL(12, 2), nullable=False)
    reference_no = Column(String(100), nullable=True)

    # ✅ Fixed for MySQL (use func.now instead of datetime.utcnow)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now(), nullable=False)
