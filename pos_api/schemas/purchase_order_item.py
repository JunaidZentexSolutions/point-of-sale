from pydantic import BaseModel, Field
from typing import Optional, Union
from decimal import Decimal


# ===================================================
# 🧾 Base Schema (Shared Fields)
# ===================================================
class PurchaseOrderItemBase(BaseModel):
    """✅ Shared fields between create, update, and output"""
    product_id: int = Field(..., description="Linked product ID")
    unit_id: int = Field(..., description="Linked unit ID")
    quantity: Union[Decimal, float] = Field(..., gt=0, description="Quantity of product")
    unit_price: Union[Decimal, float] = Field(..., ge=0, description="Price per unit")
    total_price: Union[Decimal, float] = Field(..., ge=0, description="Total = quantity × unit_price")


# ===================================================
# 🟢 Create Schema
# ===================================================
class PurchaseOrderItemCreate(PurchaseOrderItemBase):
    """Schema for creating a new purchase order item"""
    purchase_order_id: int = Field(..., description="Parent Purchase Order ID")


# ===================================================
# 🟡 Update Schema
# ===================================================
class PurchaseOrderItemUpdate(BaseModel):
    """Schema for updating an existing purchase order item"""
    product_id: Optional[int] = Field(None, description="Updated product ID")
    unit_id: Optional[int] = Field(None, description="Updated unit ID")
    quantity: Optional[Union[Decimal, float]] = Field(None, gt=0, description="Updated quantity")
    unit_price: Optional[Union[Decimal, float]] = Field(None, ge=0, description="Updated unit price")
    total_price: Optional[Union[Decimal, float]] = Field(None, ge=0, description="Updated total price")


# ===================================================
# 🔵 Output Schema
# ===================================================
class PurchaseOrderItemOut(PurchaseOrderItemBase):
    """Schema for returning purchase order item data"""
    id: int
    purchase_order_id: int

    # Optional future expansion (you can uncomment if you join tables)
    # product_name: Optional[str] = None
    # unit_name: Optional[str] = None

    class Config:
        orm_mode = True   # ✅ allows ORM (SQLAlchemy) models to work directly
        from_attributes = True
        json_encoders = {Decimal: lambda v: float(v)}  # ✅ Convert Decimal → float for frontend JSON
