from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship, validates
from sqlalchemy.sql import func
from sqlalchemy.exc import IntegrityError
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    
    # Foreign key to roles table
    role_id = Column(
        Integer, 
        ForeignKey("roles.id", ondelete="SET NULL"), 
        nullable=True,
        default=None
    )
    
    # Relationship with Role
    role = relationship("Role", back_populates="users", lazy="joined")
    
    # ✅ New relationship with Shop (one-to-many)
    shops = relationship("Shop", back_populates="user", cascade="all, delete-orphan")
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    @validates('role_id')
    def validate_role_id(self, key, role_id):
        if role_id is not None:
            from sqlalchemy.orm import Session
            from models.role import Role
            from database import SessionLocal
            db = SessionLocal()
            try:
                role = db.query(Role).filter(Role.id == role_id).first()
                if not role:
                    raise ValueError(f"Role with id {role_id} does not exist")
            finally:
                db.close()
        return role_id
    
    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', role_id={self.role_id})>"