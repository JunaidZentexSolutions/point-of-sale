from sqlalchemy import Column, Integer, ForeignKey, Numeric, TIMESTAMP, func, DateTime, String
from sqlalchemy.orm import relationship
from database import Base

class CustomerPriceHistory(Base):
    __tablename__ = "customer_price_history"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    
    # Price info
    last_unit_price = Column(Numeric(12, 2), nullable=False)
    last_quantity = Column(Numeric(10, 2), nullable=False)
    last_total_price = Column(Numeric(12, 2), nullable=False)
    
    # Transaction info
    last_sales_order_id = Column(Integer, ForeignKey("sales_orders.id", ondelete="SET NULL"), nullable=True)
    last_invoice_number = Column(String(100), nullable=True)
    
    # ✅ IMPORTANT: Yeh field add karo taki SKU ki zaroorat na pade
    product_code = Column(String(100), nullable=True)  # ✅ Alternative to SKU
    
    # Additional info
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=True)
    
    # Timestamps
    last_purchase_date = Column(DateTime, nullable=False)
    purchase_count = Column(Integer, default=1)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    customer = relationship("Customer", backref="price_history")
    product = relationship("Product", backref="customer_price_history")
    sales_order = relationship("SalesOrder", backref="price_history_items")
    unit = relationship("Unit")