"""
User Model
"""
from sqlalchemy import Column, String, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum

from database.postgres import Base


class UserRole(str, enum.Enum):
    """Roles de usuario"""
    USER = "user"
    ADMIN = "admin"


class User(Base):
    """Modelo de Usuario"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone = Column(String(20), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=False)
    
    full_name = Column(String(255), nullable=True)
    role = Column(SQLEnum(UserRole), default=UserRole.USER, nullable=False)
    
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    # enterprises = relationship("Enterprise", back_populates="user")
    # profile = relationship("EntrepreneurProfile", back_populates="user", uselist=False)
    # communities = relationship("Community", secondary="community_members", back_populates="members")
    
    def __repr__(self):
        return f"<User {self.phone}>"


