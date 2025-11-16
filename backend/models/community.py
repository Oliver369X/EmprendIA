"""
Community Model - Comunidades de emprendedores
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer, Boolean, Table
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from database.postgres import Base

# Tabla de asociación muchos-a-muchos
community_members = Table(
    'community_members',
    Base.metadata,
    Column('community_id', UUID(as_uuid=True), ForeignKey('communities.id'), primary_key=True),
    Column('user_id', UUID(as_uuid=True), ForeignKey('users.id'), primary_key=True),
    Column('joined_at', DateTime(timezone=True), server_default=func.now()),
    Column('role', String(20), default='member'),  # member, moderator, admin
)


class Community(Base):
    """Modelo de Comunidad"""
    __tablename__ = "communities"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Información básica
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)  # sector, ciudad, tipo de negocio
    
    # Tags y filtros
    tags = Column(ARRAY(String), nullable=True)
    city = Column(String(100), nullable=True)
    business_type = Column(String(100), nullable=True)
    
    # Configuración
    is_public = Column(Boolean, default=True, nullable=False)
    requires_approval = Column(Boolean, default=False, nullable=False)
    
    # Estadísticas
    member_count = Column(Integer, default=0)
    post_count = Column(Integer, default=0)
    
    # Metadata adicional
    extra_metadata = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    # members = relationship("User", secondary=community_members, back_populates="communities")  # Comentado - relación no definida en User
    posts = relationship("CommunityPost", back_populates="community", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Community {self.name}>"


class CommunityPost(Base):
    """Modelo de Post en comunidad"""
    __tablename__ = "community_posts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    community_id = Column(UUID(as_uuid=True), ForeignKey("communities.id"), nullable=False, index=True)
    author_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Contenido
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    
    # Tipo de post
    post_type = Column(String(50), default='discussion')  # discussion, question, success_story, help
    
    # Interacciones
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    
    # Metadata
    tags = Column(ARRAY(String), nullable=True)
    extra_metadata = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    community = relationship("Community", back_populates="posts")
    comments = relationship("CommunityComment", back_populates="post", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Post {self.id} - {self.title}>"


class CommunityComment(Base):
    """Modelo de Comentario en post"""
    __tablename__ = "community_comments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    post_id = Column(UUID(as_uuid=True), ForeignKey("community_posts.id"), nullable=False, index=True)
    author_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Contenido
    content = Column(Text, nullable=False)
    
    # Respuesta a otro comentario
    parent_comment_id = Column(UUID(as_uuid=True), ForeignKey("community_comments.id"), nullable=True)
    
    likes_count = Column(Integer, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    post = relationship("CommunityPost", back_populates="comments")
    parent = relationship("CommunityComment", remote_side=[id])
    
    def __repr__(self):
        return f"<Comment {self.id}>"

