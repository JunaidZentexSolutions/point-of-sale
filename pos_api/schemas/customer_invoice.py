from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class CustomerInvoiceBase(BaseModel):
    customer_name: str
    company_name: Optional[str] = None
    contact_number: Optional[str] = None
    email: Optional[EmailStr] = None
    shop_address: Optional[str] = None

class CustomerInvoiceCreate(CustomerInvoiceBase):
    pass

class CustomerInvoiceUpdate(CustomerInvoiceBase):
    pass

class CustomerInvoice(CustomerInvoiceBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
