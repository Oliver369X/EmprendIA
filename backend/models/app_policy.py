"""
App Policy Model - Configuración dinámica de la app
Permite editar/borrar módulos y políticas dinámicamente
"""
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from database.postgres import Base


class AppPolicy(Base):
    """Políticas y configuración dinámica de la app"""
    __tablename__ = "app_policies"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Información básica
    name = Column(String(255), nullable=False, unique=True, index=True)
    category = Column(String(100), nullable=False)  # module, feature, tool, agent
    description = Column(Text, nullable=True)
    
    # Configuración
    is_enabled = Column(Boolean, default=True, nullable=False)
    is_visible = Column(Boolean, default=True, nullable=False)
    
    # Configuración dinámica
    config = Column(JSONB, nullable=True)  # Configuración específica del módulo
    extra_metadata = Column(JSONB, nullable=True)  # Metadata adicional
    
    # Control de versiones
    version = Column(String(20), default="1.0.0")
    parent_id = Column(UUID(as_uuid=True), ForeignKey("app_policies.id"), nullable=True)
    
    # Auditoría
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)  # Soft delete
    
    # Relationships
    # parent = relationship("AppPolicy", remote_side=[id])
    # creator = relationship("User")
    
    def __repr__(self):
        return f"<AppPolicy {self.name} - {self.category}>"


class AppModule(Base):
    """Módulos de la app que pueden ser editados/borrados dinámicamente"""
    __tablename__ = "app_modules"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    policy_id = Column(UUID(as_uuid=True), ForeignKey("app_policies.id"), nullable=True)
    
    # Información básica
    name = Column(String(255), nullable=False, unique=True, index=True)
    module_type = Column(String(100), nullable=False)  # agent, tool, feature, screen
    description = Column(Text, nullable=True)
    
    # Estado
    is_active = Column(Boolean, default=True, nullable=False)
    is_consumable = Column(Boolean, default=True, nullable=False)  # Si puede ser usado
    
    # Configuración
    config = Column(JSONB, nullable=True)  # Configuración del módulo
    dependencies = Column(JSONB, nullable=True)  # Módulos de los que depende
    
    # Metadata
    extra_metadata = Column(JSONB, nullable=True)
    
    # Control de versiones
    version = Column(String(20), default="1.0.0")
    
    # Auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)  # Soft delete
    
    # Relationships
    # policy = relationship("AppPolicy", back_populates="modules")
    
    def __repr__(self):
        return f"<AppModule {self.name} - {self.module_type}>"

