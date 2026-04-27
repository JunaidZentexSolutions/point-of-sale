from sqlalchemy import Column, Integer, ForeignKey, String, DateTime, Numeric, Enum
from sqlalchemy.sql import func  # ✅ Yahan "sqlalchemy" hai, "sqlchemy" nahi
from sqlalchemy.orm import relationship
from database import Base
import enum

class PaymentStatusEnum(str, enum.Enum):
    pending = "pending"
    partial = "partial"
    paid = "paid"

# ✅ New Enum for Order Status
class OrderStatusEnum(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    cancelled = "cancelled"
    processing = "processing"

class SalesOrder(Base):
    __tablename__ = "sales_orders"

    id = Column(Integer, primary_key=True, index=True)
    branch_id = Column(Integer, ForeignKey("branches.id", ondelete="CASCADE"))
    
    # ✅ NEW COLUMN: shop_id (NULL for POS, value for Mobile App)
    shop_id = Column(Integer, ForeignKey("shops.id", ondelete="SET NULL"), nullable=True)
    
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    order_date = Column(DateTime(timezone=True), server_default=func.now())
    total_amount = Column(Numeric(12, 2), nullable=False)
    discount = Column(Numeric(12, 2), default=0.00)
    tax_amount = Column(Numeric(12, 2), default=0.00)
    grand_total = Column(Numeric(12, 2), nullable=False)
    payment_status = Column(Enum(PaymentStatusEnum), default=PaymentStatusEnum.pending)
    
    # ✅ NEW COLUMN: status (POS = 'completed', Mobile = 'pending')
    status = Column(Enum(OrderStatusEnum), default=OrderStatusEnum.completed, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # ✅ Updated Relationships
    user = relationship("User", backref="sales_orders")
    shop = relationship("Shop", backref="sales_orders")
    items = relationship("SalesOrderItem", back_populates="sales_order", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<SalesOrder(id={self.id}, order_date={self.order_date}, grand_total={self.grand_total}, status={self.status})>"