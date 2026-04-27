from sqlalchemy import Column, Integer, ForeignKey, Enum, Numeric, String, DateTime, func
from database import Base
import enum

class RefundMethodEnum(enum.Enum):
    cash = "cash"
    bank_transfer = "bank_transfer"
    mobile_wallet = "mobile_wallet"
    store_credit = "store_credit"

class SalesReturnPayment(Base):
    __tablename__ = "sales_return_payments"

    id = Column(Integer, primary_key=True, index=True)
    sales_return_id = Column(Integer, ForeignKey("sales_returns.id", ondelete="CASCADE"))
    refund_date = Column(DateTime, default=func.now())
    refund_method = Column(Enum(RefundMethodEnum), nullable=False)
    refund_amount = Column(Numeric(12, 2), nullable=False)
    reference_no = Column(String(100), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
