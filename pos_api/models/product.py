from sqlalchemy import Column, Integer, String, ForeignKey, Numeric, Boolean, TIMESTAMP, func
from database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    
    # category_id اور unit_id کو nullable=True بنا دیں
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=True)
    
    purchase_price = Column(Numeric(10, 2), default=0.00)
    selling_price = Column(Numeric(10, 2), nullable=False)
    stock_quantity = Column(Integer, default=0)
    
    # allow_return اور tax_percentage کو اگر استعمال نہیں کر رہے تو comment out کر دیں
    # allow_return = Column(Boolean, default=True)
    # tax_percentage = Column(Numeric(5, 2), default=0.00)
    
    is_active = Column(Boolean, default=True)
    low_stock_threshold = Column(Integer, default=0)
    image_path = Column(String(255), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())