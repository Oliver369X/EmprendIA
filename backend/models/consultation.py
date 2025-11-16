"""
Consultation Model
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SQLEnum, Text, Integer, Float
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid
import enum

from database.postgres import Base


class ConsultationStatus(str, enum.Enum):
    """Estado de la consulta"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ConsultationType(str, enum.Enum):
    """Tipo de consulta"""
    FINANCIAL = "financial"
    MARKET = "market"
    REGULATORY = "regulatory"
    TASKS = "tasks"
    LOCATION = "location"
    GENERAL = "general"


class Consultation(Base):
    """Modelo de Consulta"""
    __tablename__ = "consultations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    enterprise_id = Column(UUID(as_uuid=True), ForeignKey("enterprises.id"), nullable=True)
    
    # Consulta
    query = Column(Text, nullable=False)
    consultation_type = Column(SQLEnum(ConsultationType), nullable=False)
    status = Column(SQLEnum(ConsultationStatus), default=ConsultationStatus.PENDING)
    
    # Respuesta
    response = Column(JSONB, nullable=True)
    agents_used = Column(JSONB, nullable=True)  # Lista de agentes utilizados
    
    # Métricas
    processing_time_seconds = Column(Float, nullable=True)
    tokens_used = Column(Integer, nullable=True)
    
    # Canal de origen
    source = Column(String(50), default="api")  # api, whatsapp, web
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    def __repr__(self):
        return f"<Consultation {self.id} - {self.status}>"

