from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP, func
from database import Base

class Unit(Base):
    __tablename__ = "units"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)

    item = Column(Text, nullable=False)
    description = Column(Text, nullable=True)

    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
