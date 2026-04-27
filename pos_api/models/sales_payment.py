from sqlalchemy import Column, Integer, ForeignKey, Enum, Numeric, String, DateTime, func
from database import Base
import enum

class PaymentMethodEnum(enum.Enum):
    cash = "cash"
    credit_card = "credit_card"
    debit_card = "debit_card"
    bank_transfer = "bank_transfer"
    mobile_wallet = "mobile_wallet"

class SalesPayment(Base):
    __tablename__ = "sales_payments"

    id = Column(Integer, primary_key=True, index=True)
    sales_order_id = Column(Integer, ForeignKey("sales_orders.id", ondelete="CASCADE"))
    payment_date = Column(DateTime, default=func.now())
    payment_method = Column(Enum(PaymentMethodEnum), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    reference_no = Column(String(100), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
