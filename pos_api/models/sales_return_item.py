from sqlalchemy import Column, Integer, ForeignKey, Numeric, Boolean
from database import Base

class SalesReturnItem(Base):
    __tablename__ = "sales_return_items"

    id = Column(Integer, primary_key=True, index=True)
    sales_return_id = Column(Integer, ForeignKey("sales_returns.id", ondelete="CASCADE"))
    product_id = Column(Integer, ForeignKey("products.id"))
    unit_id = Column(Integer, ForeignKey("units.id"))
    quantity = Column(Numeric(10, 2), nullable=False)
    refund_amount = Column(Numeric(12, 2), nullable=False)
    is_returnable = Column(Boolean, default=True)
