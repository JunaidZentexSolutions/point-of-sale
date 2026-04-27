from pydantic import BaseModel, ConfigDict, Field, validator
from decimal import Decimal
from typing import Optional
from datetime import datetime

class SalesOrderItemBase(BaseModel):
    sales_order_id: int = Field(..., gt=0, description="Sales order ID")
    product_id: int = Field(..., gt=0, description="Product ID")
    unit_id: int = Field(..., gt=0, description="Unit ID")
    quantity: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    unit_price: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    total_price: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    
    # Optional: Use simple validation without complex float comparison
    @validator('total_price')
    def validate_total_price(cls, v, values):
        if 'quantity' in values and 'unit_price' in values:
            expected = values['quantity'] * values['unit_price']
            # Simple check without float comparison
            if v != expected:
                return expected  # Auto-correct if mismatch
        return v

class SalesOrderItemCreate(SalesOrderItemBase):
    pass

class SalesOrderItemUpdate(SalesOrderItemBase):
    pass

class SalesOrderItemOut(SalesOrderItemBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    product_name: Optional[str] = None
    unit_name: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)

# Alias for backward compatibility
SalesOrderItemSchema = SalesOrderItemOut