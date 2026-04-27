from sqlalchemy import Column, Integer, ForeignKey, Enum, Numeric
from database import Base
import enum

class AdjustmentType(str, enum.Enum):
    increase = "increase"
    decrease = "decrease"

class StockAdjustmentItem(Base):
    __tablename__ = "stock_adjustment_items"

    id = Column(Integer, primary_key=True, index=True)
    stock_adjustment_id = Column(Integer, ForeignKey("stock_adjustments.id", ondelete="CASCADE"))
    product_id = Column(Integer, ForeignKey("products.id"))
    unit_id = Column(Integer, ForeignKey("units.id"))
    adjusted_quantity = Column(Numeric(10, 2), nullable=False)
    adjustment_type = Column(Enum(AdjustmentType), nullable=False)
