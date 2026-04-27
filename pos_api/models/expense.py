from sqlalchemy import Column, Integer, ForeignKey, Text, Date, String, DECIMAL, Enum, TIMESTAMP
from sqlalchemy.sql import func
from database import Base
import enum

class PaymentMethodEnum(str, enum.Enum):
    cash = 'cash'
    bank_transfer = 'bank_transfer'
    cheque = 'cheque'
    mobile_wallet = 'mobile_wallet'

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    expense_category_id = Column(Integer, ForeignKey("expense_categories.id"), nullable=False)
    amount = Column(DECIMAL(12, 2), nullable=False)
    description = Column(Text, nullable=True)
    expense_date = Column(Date, nullable=False)
    payment_method = Column(Enum(PaymentMethodEnum), nullable=False)
    reference_no = Column(String(100), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    # ✅ Fixed for MySQL compatibility
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now(), nullable=False)
