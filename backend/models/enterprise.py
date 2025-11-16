"""
Enterprise Model
"""
from sqlalchemy import Column, String, DateTime, Float, ForeignKey, Enum as SQLEnum, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum

from database.postgres import Base


class BusinessType(str, enum.Enum):
    """Tipos de negocio"""
    RESTAURANT = "restaurant"
    RETAIL = "retail"
    SERVICES = "services"
    MANUFACTURING = "manufacturing"
    AGRICULTURE = "agriculture"
    OTHER = "other"


class LegalStructure(str, enum.Enum):
    """Estructura legal"""
    INDIVIDUAL = "individual"
    SRL = "srl"
    SA = "sa"
    COOPERATIVE = "cooperative"


class Enterprise(Base):
    """Modelo de Emprendimiento"""
    __tablename__ = "enterprises"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Información básica
    name = Column(String(255), nullable=True)
    business_type = Column(SQLEnum(BusinessType), nullable=False)
    description = Column(String(1000), nullable=True)
    
    # Ubicación
    city = Column(String(100), nullable=True)
    address = Column(String(500), nullable=True)
    zone = Column(String(100), nullable=True)
    
    # Financiero
    initial_capital = Column(Float, nullable=True)
    monthly_sales = Column(Float, nullable=True)
    monthly_costs = Column(Float, nullable=True)
    
    # Legal
    legal_structure = Column(SQLEnum(LegalStructure), nullable=True)
    nit = Column(String(50), nullable=True)
    is_formalized = Column(Boolean, default=False)
    
    # Metadata
    additional_data = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship
    # user = relationship("User", back_populates="enterprises")
    
    def __repr__(self):
        return f"<Enterprise {self.name or self.id}>"

