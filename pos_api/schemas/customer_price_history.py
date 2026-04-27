# schemas/customer_price_history.py - MINIMAL FIX

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class CustomerPriceHistoryBase(BaseModel):
    customer_id: int
    product_id: int
    last_unit_price: float
    last_quantity: float
    last_total_price: float
    last_sales_order_id: Optional[int] = None
    last_invoice_number: Optional[str] = None
    unit_id: Optional[int] = None

class CustomerPriceHistoryCreate(CustomerPriceHistoryBase):
    last_purchase_date: datetime = datetime.now()

class CustomerPriceHistoryUpdate(BaseModel):
    last_unit_price: Optional[float] = None
    last_quantity: Optional[float] = None
    last_total_price: Optional[float] = None
    last_sales_order_id: Optional[int] = None
    last_invoice_number: Optional[str] = None
    last_purchase_date: Optional[datetime] = None
    purchase_count: Optional[int] = None

class CustomerPriceHistory(CustomerPriceHistoryBase):
    id: int
    last_purchase_date: datetime
    purchase_count: int
    created_at: datetime
    updated_at: datetime
    
    # ✅ CHANGED: product_sku ko optional kiya aur default None
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    product_sku: Optional[str] = None  # ✅ Optional, can be None
    
    model_config = ConfigDict(from_attributes=True)

# ✅ CHANGED: product_sku ko optional banaya
class CustomerLastPriceResponse(BaseModel):
    customer_id: int
    product_id: int
    last_unit_price: float
    last_purchase_date: datetime
    purchase_count: int
    product_name: str
    product_sku: Optional[str] = None  # ✅ Optional instead of required
    customer_name: str
    
    model_config = ConfigDict(from_attributes=True)

# ✅ NEW: SKU-free alternative
class CustomerPriceResponse(BaseModel):
    success: bool
    customer_id: int
    product_id: int
    price: Optional[float] = None
    message: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)