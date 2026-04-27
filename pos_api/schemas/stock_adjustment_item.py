from pydantic import BaseModel
from typing import Literal

class StockAdjustmentItemBase(BaseModel):
    stock_adjustment_id: int
    product_id: int
    unit_id: int
    adjusted_quantity: float
    adjustment_type: Literal["increase", "decrease"]

class StockAdjustmentItemCreate(StockAdjustmentItemBase):
    pass

class StockAdjustmentItemUpdate(StockAdjustmentItemBase):
    pass

class StockAdjustmentItemOut(StockAdjustmentItemBase):
    id: int

    class Config:
        from_attributes = True
