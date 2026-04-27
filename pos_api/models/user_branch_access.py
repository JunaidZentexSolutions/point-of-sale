from sqlalchemy import Column, Integer, ForeignKey
from database import Base

class UserBranchAccess(Base):
    __tablename__ = "user_branch_access"
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id", ondelete="CASCADE"), primary_key=True)
