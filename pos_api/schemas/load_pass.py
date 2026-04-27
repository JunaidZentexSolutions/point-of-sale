from pydantic import BaseModel
from typing import List, Optional
from datetime import date, datetime
from decimal import Decimal

class LoadPassFilters(BaseModel):
    start_date: date
    end_date: date
    user_ids: Optional[List[int]] = None

class LoadPassProduct(BaseModel):
    product_id: int
    product_name: str
    total_quantity: Decimal

class LoadPassResponse(BaseModel):
    filters: LoadPassFilters
    products: List[LoadPassProduct]

class LoadPassOrderItemDetail(BaseModel):
    sales_order_id: int
    order_date: datetime
    customer_name: str
    user_name: str
    quantity: Decimal
    unit_price: Decimal
    total_price: Decimal

class LoadPassProductDetailResponse(BaseModel):
    product_id: int
    product_name: str
    orders: List[LoadPassOrderItemDetail]