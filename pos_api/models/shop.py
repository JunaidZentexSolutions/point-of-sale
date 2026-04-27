from sqlalchemy import Column, Integer, String, Text, Enum, DECIMAL, TIME, TIMESTAMP, func, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Shop(Base):
    __tablename__ = "shops"

    id = Column(Integer, primary_key=True, index=True)

    # ✅ New column: user_id (foreign key to users table)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    name = Column(String(255), nullable=False)
    owner_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    email = Column(String(255), nullable=True)

    logo = Column(String(255), nullable=True)

    address_line = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)

    latitude = Column(DECIMAL(10, 8), nullable=True)
    longitude = Column(DECIMAL(11, 8), nullable=True)

    currency = Column(String(10), default="USD")
    tax_rate = Column(DECIMAL(5, 2), default=0.00)

    opening_time = Column(TIME, nullable=True)
    closing_time = Column(TIME, nullable=True)

    working_days = Column(String(100), nullable=True)

    status = Column(Enum("active", "inactive", "suspended", name="shop_status"), default="active")

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # ✅ Relationship (optional but recommended)
    user = relationship("User", back_populates="shops")