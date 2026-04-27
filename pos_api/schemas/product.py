from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProductBase(BaseModel):
    name: str
    category_id: Optional[int] = None
    unit_id: Optional[int] = None
    purchase_price: Optional[float] = 0.0
    selling_price: float
    stock_quantity: Optional[int] = 0
    is_active: Optional[bool] = True
    low_stock_threshold: Optional[int] = 0
    image_path: Optional[str] = None
    # allow_return اور tax_percentage کو ہٹا دیں اگر استعمال نہیں کر رہے

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category_id: Optional[int] = None
    unit_id: Optional[int] = None
    purchase_price: Optional[float] = None
    selling_price: Optional[float] = None
    stock_quantity: Optional[int] = None
    is_active: Optional[bool] = None
    low_stock_threshold: Optional[int] = None
    image_path: Optional[str] = None

class Product(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True