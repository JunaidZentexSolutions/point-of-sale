from sqlalchemy import Column, Integer, ForeignKey, Date, DECIMAL, Enum, TIMESTAMP
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import enum


class PurchaseStatusEnum(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    cancelled = "cancelled"


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    
    # ✅ branch_id optional / default handled in backend logic
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=True)  

    purchase_date = Column(Date, nullable=False)

    order_discount = Column(DECIMAL(12, 2), default=0.00)
    order_tax = Column(DECIMAL(12, 2), default=0.00)
    total_amount = Column(DECIMAL(12, 2), nullable=False)

    status = Column(Enum(PurchaseStatusEnum), default=PurchaseStatusEnum.pending)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # ✅ Relationship: this connects PurchaseOrder → PurchaseOrderItem
    items = relationship(
        "PurchaseOrderItem",             # name of the target model
        back_populates="purchase_order", # link back from item → order
        cascade="all, delete-orphan",    # delete items if order deleted
        lazy="joined"                    # auto-join items when fetching order
    )
