"""
Conversation Model - Conversaciones persistentes con contexto
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from database.postgres import Base


class Conversation(Base):
    """Modelo de Conversación con contexto"""
    __tablename__ = "conversations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entrepreneur_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # Información básica
    title = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Contexto de la conversación
    context = Column(JSONB, nullable=True)  # Contexto acumulado
    summary = Column(Text, nullable=True)  # Resumen de la conversación
    
    # Metadata
    total_messages = Column(Integer, default=0)
    last_message_at = Column(DateTime(timezone=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    messages = relationship("ConversationMessage", back_populates="conversation", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Conversation {self.id} - {self.title}>"


class ConversationMessage(Base):
    """Modelo de Mensaje en una conversación"""
    __tablename__ = "conversation_messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False, index=True)
    
    # Contenido
    message = Column(Text, nullable=False)  # Mensaje del usuario
    response = Column(Text, nullable=True)  # Respuesta del agente
    
    # Metadata
    sender = Column(String(20), nullable=False)  # 'user' o 'agent'
    intent = Column(String(50), nullable=True)  # Intención detectada
    agents_used = Column(JSON, nullable=True)  # Lista de agentes usados
    
    # Respuesta completa del orchestrator
    orchestrator_response = Column(JSONB, nullable=True)
    
    # Contexto en este momento
    context_snapshot = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    
    def __repr__(self):
        return f"<Message {self.id} - {self.sender}>"



