from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProductImageBase(BaseModel):
    image_path: str
    is_primary: Optional[bool] = False

class ProductImageCreate(ProductImageBase):
    product_id: int

class ProductImageUpdate(BaseModel):
    is_primary: Optional[bool] = None

class ProductImage(ProductImageBase):
    id: int
    product_id: int
    created_at: datetime

    class Config:
        from_attributes = True
