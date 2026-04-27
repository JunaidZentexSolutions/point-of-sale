from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum
from schemas.sales_order_item import SalesOrderItemOut   # ✅ ADD THIS IMPORT
from schemas.user import UserOut  # ✅ Import UserOut schema (agar hai to)

class PaymentStatusEnum(str, Enum):
    pending = "pending"
    partial = "partial"
    paid = "paid"

# ✅ NEW: Order Status Enum
class OrderStatusEnum(str, Enum):
    pending = "pending"
    completed = "completed"
    cancelled = "cancelled"
    processing = "processing"

class SalesOrderBase(BaseModel):
    branch_id: int
    shop_id: Optional[int] = None  # ✅ NEW: shop_id column (NULL for POS, value for Mobile)
    customer_id: Optional[int] = None
    user_id: int  # ✅ ADDED user_id field
    order_date: Optional[datetime] = None
    total_amount: float
    discount: Optional[float] = 0.00
    tax_amount: Optional[float] = 0.00
    grand_total: float
    payment_status: Optional[PaymentStatusEnum] = PaymentStatusEnum.pending
    status: Optional[OrderStatusEnum] = OrderStatusEnum.completed  # ✅ NEW: status column (default completed for POS)

class SalesOrderCreate(SalesOrderBase):
    pass

class SalesOrderUpdate(SalesOrderBase):
    # ✅ Override to make all fields optional for update
    branch_id: Optional[int] = None
    shop_id: Optional[int] = None
    customer_id: Optional[int] = None
    user_id: Optional[int] = None
    order_date: Optional[datetime] = None
    total_amount: Optional[float] = None
    discount: Optional[float] = None
    tax_amount: Optional[float] = None
    grand_total: Optional[float] = None
    payment_status: Optional[PaymentStatusEnum] = None
    status: Optional[OrderStatusEnum] = None

class SalesOrderOut(SalesOrderBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    # ✅ VERY IMPORTANT: Only items of this sales order will show
    items: List[SalesOrderItemOut] = []
    # ✅ OPTIONAL: Add user details if you want
    # user: Optional[UserOut] = None
    
    model_config = ConfigDict(from_attributes=True)