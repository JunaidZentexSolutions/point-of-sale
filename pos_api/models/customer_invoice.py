from sqlalchemy import Column, Integer, String, TIMESTAMP, func
from database import Base

class CustomerInvoice(Base):
    __tablename__ = "customer_invoices"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(100), nullable=False)
    company_name = Column(String(100), nullable=True)
    contact_number = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    shop_address = Column(String(255), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
