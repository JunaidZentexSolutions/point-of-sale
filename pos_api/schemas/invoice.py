from pydantic import BaseModel
from typing import List, Optional
from datetime import date

# -------------------------------
# 🧾 Invoice Item Schema
# -------------------------------
class InvoiceItemCreate(BaseModel):
    product_id: int
    description: Optional[str] = None
    quantity: float
    unit_price: float
    discount: Optional[float] = 0.0      # ✅ Added
    tax_rate: Optional[float] = 0.0      # ✅ Added
    tax_amount: Optional[float] = 0.0    # ✅ Added
    total_price: float

# -------------------------------
# 🧾 Invoice Create Schema
# -------------------------------
class InvoiceCreate(BaseModel):
    invoice_number: str
    sales_order_id: int
    customer_id: int
    invoice_date: date
    due_date: Optional[date] = None      # ✅ Added earlier
    subtotal_amount: float
    discount_amount: float
    tax_amount: float
    total_amount: float
    items: List[InvoiceItemCreate]

# -------------------------------
# 🧾 Invoice Response Schema
# -------------------------------
class InvoiceResponse(InvoiceCreate):
    id: int

    class Config:
        from_attributes = True
