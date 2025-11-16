"""
Entrepreneur Profile Model - Perfil extendido de emprendedor
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer, Float, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from database.postgres import Base


class EntrepreneurProfile(Base):
    """Perfil extendido de emprendedor con estadísticas y preferencias"""
    __tablename__ = "entrepreneur_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False, index=True)
    
    # Información personal extendida
    bio = Column(Text, nullable=True)
    profile_picture_url = Column(String(500), nullable=True)
    city = Column(String(100), nullable=True)
    birth_date = Column(DateTime, nullable=True)
    
    # Experiencia
    years_experience = Column(Integer, nullable=True)
    previous_businesses = Column(Integer, default=0)
    skills = Column(ARRAY(String), nullable=True)  # Habilidades del emprendedor
    
    # Preferencias
    preferred_language = Column(String(10), default='es')
    notification_preferences = Column(JSONB, nullable=True)
    ui_preferences = Column(JSONB, nullable=True)  # Tema, tamaño de texto, etc.
    
    # Estadísticas de uso
    total_queries = Column(Integer, default=0)
    total_conversations = Column(Integer, default=0)
    total_audio_queries = Column(Integer, default=0)
    favorite_agents = Column(JSON, nullable=True)  # Agentes más usados
    
    # Comunidades
    communities_joined = Column(Integer, default=0)
    communities_created = Column(Integer, default=0)
    
    # Logros y badges
    achievements = Column(JSONB, nullable=True)
    badges = Column(ARRAY(String), nullable=True)
    
    # Metadata
    extra_metadata = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_active_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    # user = relationship("User", back_populates="profile")
    
    def __repr__(self):
        return f"<EntrepreneurProfile {self.user_id}>"

