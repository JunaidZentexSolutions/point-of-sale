from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP, ForeignKey
from database import Base
from datetime import datetime

class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    parent_branch_id = Column(Integer, ForeignKey("branches.id", ondelete="SET NULL", onupdate="CASCADE"), nullable=True)
    address = Column(Text, nullable=True)
    contact = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
