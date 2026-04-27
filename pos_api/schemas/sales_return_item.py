from pydantic import BaseModel
from decimal import Decimal
from typing import Optional

class SalesReturnItemBase(BaseModel):
    sales_return_id: int
    product_id: int
    unit_id: int
    quantity: Decimal
    refund_amount: Decimal
    is_returnable: Optional[bool] = True

class SalesReturnItemCreate(SalesReturnItemBase):
    pass

class SalesReturnItemUpdate(SalesReturnItemBase):
    pass

class SalesReturnItemOut(SalesReturnItemBase):
    id: int

    class Config:
        from_attributes = True
